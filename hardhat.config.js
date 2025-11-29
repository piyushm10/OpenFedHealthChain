require("@nomicfoundation/hardhat-toolbox");

/** @type import('hardhat/config').HardhatUserConfig */
module.exports = {
  solidity: "0.8.20",

  paths: {
    sources: "./code/blockchain/contracts",
    artifacts: "./artifacts"
  },

  networks: {
    ganache: {
      // Change the port from 8545 to 7545 to match your Ganache
      url: "http://127.0.0.1:7545", 
    },
  },
};