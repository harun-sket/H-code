#!/usr/bin/env node

const { execSync } = require('child_process');
const path = require('path');
const fs = require('fs');

const args = process.argv.slice(2);

if (args.length === 0) {
    console.log('H-code CLI');
    console.log('Usage: hcode run <file.hcode>');
    process.exit(1);
}

const command = args[0];

if (command === 'run') {
    if (args.length < 2) {
        console.error('Error: Please specify a .hcode file');
        process.exit(1);
    }
    
    const hcodeFile = args[1];
    
    if (!fs.existsSync(hcodeFile)) {
        console.error(`Error: File '${hcodeFile}' not found`);
        process.exit(1);
    }
    
    const compilerPath = path.join(__dirname, 'hcode_compiler.py');
    
    try {
        execSync(`python ${compilerPath} ${hcodeFile}`, { stdio: 'inherit' });
    } catch (error) {
        process.exit(1);
    }
} else {
    console.error(`Unknown command: ${command}`);
    console.log('Available commands: run');
    process.exit(1);
}
