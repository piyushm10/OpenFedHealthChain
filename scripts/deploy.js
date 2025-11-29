const hre = require("hardhat");

async function main() {
  console.log("Deploying ModelProof contract...");

  const modelProof = await hre.ethers.deployContract("ModelProof");

  await modelProof.waitForDeployment();

  console.log(
    `✅ ModelProof contract deployed to ${modelProof.target}`
  );
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});