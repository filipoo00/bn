# Boolean Network Reconstruction Project (BNet & BNFinder)

This project provides a complete pipeline for generating Boolean networks, simulating trajectories, and reconstructing the network structure using the BNFinder2 tool.

## Project Structure

* BNet/: Handles ground-truth generation, trajectory simulation, and evaluation.
* BNFinder/: Manages the reconstruction process using the BNFinder2 tool.

---

## Environment Setup (Virtual Envs)

Both modules use separate virtual environments. You need to initialize them before running the scripts.

1. Setup BNet environment:
```bash
   cd BNet
   python -m venv venv
   source venv/bin/activate 
   pip install -r requirements.txt
```

2. Setup BNFinder environment:
```bash
   cd BNFinder
   python -m venv venv
   source venv/bin/activate 
   pip install -r requirements.txt
```

---

## Workflow

Always activate the corresponding virtual environment and run scripts from their respective 'src/' directories.

1. Generate Data (BNet)
```bash
    cd BNet/src
    python main.py gen
```
  Output: Data stored in BNet/data/trajectories/

2. Reconstruct Networks (BNFinder)
```bash
     cd BNFinder/src
     python script.py
```
 Output: .sif files in BNFinder/data/reconstructions/

1. Evaluate Results (BNet)
```bash
     cd BNet/src
     python main.py eval
```
   - Output: CSV reports in BNet/data/evaluations/

---
