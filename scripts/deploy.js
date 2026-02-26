import fs from "fs";
import path from "path";
import solc from "solc";
import { ethers } from "ethers";
import * as dotenv from "dotenv";
import { fileURLToPath } from 'url';

dotenv.config();

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

async function main() {
    console.log("Compiling CertificateVerifier.sol with solc...");
    const contractPath = path.resolve(__dirname, "../contracts/CertificateVerifier.sol");
    const source = fs.readFileSync(contractPath, "utf8");

    const input = {
        language: "Solidity",
        sources: {
            "CertificateVerifier.sol": {
                content: source,
            },
        },
        settings: {
            outputSelection: {
                "*": {
                    "*": ["abi", "evm.bytecode"],
                },
            },
        },
    };

    const output = JSON.parse(solc.compile(JSON.stringify(input)));

    if (output.errors) {
        output.errors.forEach(err => console.error(err.formattedMessage));
        const hasError = output.errors.some(err => err.severity === 'error');
        if (hasError) {
            throw new Error("Compilation failed");
        }
    }

    const contract = output.contracts["CertificateVerifier.sol"]["CertificateVerifier"];
    const abi = contract.abi;
    const bytecode = contract.evm.bytecode.object;

    // Save ABI
    fs.writeFileSync(
        path.join(__dirname, "../contract_abi.json"),
        JSON.stringify(abi, null, 2)
    );
    console.log("Saved ABI to contract_abi.json");

    console.log("Connecting to network...");
    const provider = new ethers.JsonRpcProvider(process.env.INFURA_URL);
    const wallet = new ethers.Wallet(process.env.PRIVATE_KEY, provider);

    console.log("Deploying contract with account:", wallet.address);
    const balance = await provider.getBalance(wallet.address);
    console.log("Account balance (ETH):", ethers.formatEther(balance));

    const factory = new ethers.ContractFactory(abi, bytecode, wallet);
    const verifier = await factory.deploy();

    console.log("Transaction sent! Waiting for confirmation...");
    await verifier.waitForDeployment();

    const address = await verifier.getAddress();
    console.log("🚀 CertificateVerifier deployed to:", address);

    // Auto-update .env
    const envPath = path.join(__dirname, "../.env");
    let envContent = fs.readFileSync(envPath, 'utf8');
    if (envContent.includes('CONTRACT_ADDRESS=')) {
        envContent = envContent.replace(/CONTRACT_ADDRESS=.*/g, `CONTRACT_ADDRESS=${address}`);
    } else {
        envContent += `\nCONTRACT_ADDRESS=${address}\n`;
    }
    fs.writeFileSync(envPath, envContent);
    console.log("Added CONTRACT_ADDRESS to .env");
}

main().catch((error) => {
    console.error(error);
    process.exitCode = 1;
});
