# Git LFS: How to migrate large files and avoid future pushes >100MB

This project stores model binaries externally — they should not be committed to Git. GitHub rejects files larger than 100MB; use Git LFS to store model files and checkpoints.

Quick steps to set up Git LFS locally:

1. Install Git LFS (Mac):

   brew install git-lfs

2. Initialize LFS in your repo:

   git lfs install

3. Create or update `\.gitattributes` with files to track. We already include common model formats in this repo. Make sure `.gitattributes` is committed:

   git add .gitattributes
   git commit -m "Track model files with Git LFS"

4. Track any new large file types (optional):

   git lfs track "*.safetensors" "*.pt" "*.ckpt"
   git add .gitattributes
   git commit -m "Add LFS tracking for additional model types"

Migrating existing large files already committed
------------------------------------------------
If you've already committed files >100MB (for example `model/fallback-t5/model.safetensors`), follow one of these approaches.

Option A (recommended): Use `git lfs migrate` to rewrite history and convert large files to LFS-managed objects:

   # Required: git-lfs v2.3+
   git lfs install
   git lfs migrate import --include="*.safetensors,*.pt,*.pth,*.ckpt,*.bin,*.onnx,*.pb,*.h5" \
       --include-ref=refs/heads/main

After the rewrite, force push to your remote branch (careful! this rewrites history):

   git push origin main --force

Option B: If you want to remove the file and re-add it under LFS without rewriting history:

   git lfs install
   git lfs track "*.safetensors"
   git add .gitattributes
   git commit -m "Track safetensors with LFS"

   git rm --cached path/to/large-file.safetensors
   git commit -m "Remove large file from repo (add to LFS instead)"
   git add path/to/large-file.safetensors
   git commit -m "Add large file under LFS"
   git push origin main

Notes & best practices
-----------------------
- Always back up the repo (clone it) before running history-rewriting tools.
- `git lfs migrate import` rewrites local history — coordinate with your team.
- Consider hosting model artifacts in an external registry or S3 bucket and keep small reference files in the repo instead.
- Use `.gitignore` to block files you want to keep out of the repo permanently (already updated).

Need help running these commands or cleaning history? Ask for help and include your repo backup or a short list of the files you want to migrate.
