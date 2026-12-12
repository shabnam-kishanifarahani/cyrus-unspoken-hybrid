# Publishing to GitHub and sharing with your professor

This public-ready package intentionally **excludes** the professor's feedback transcript and the team's original PowerPoint, which should not be posted publicly without permission. Your complete private project bundle remains separate.

## GitHub website (simplest workflow)

1. Create a **new, empty repository** named `cyrus-unspoken-hybrid` on GitHub. Choose **Private** if you want to share only with invited collaborators or the professor; choose **Public** only after your team agrees to publish the data and code. Leave GitHub's README, license, and .gitignore checkboxes **unchecked**, since the package already contains a README and ignore rules.
2. Extract this ZIP. The extracted folder contains `README.md`, `run_hybrid.py`, and `index.html` at the top level.
3. Open a terminal **inside that folder**. Run:

```bash
git init
git branch -M main
git add .
git commit -m "Publish Cyrus Unspoken hybrid research prototype"
git remote add origin https://github.com/YOUR_USERNAME/cyrus-unspoken-hybrid.git
git push -u origin main
```

Replace `YOUR_USERNAME` with your GitHub username. GitHub will ask you to authenticate if necessary. The commands assume Git is installed and that the remote repo is empty.

4. The code appears at `https://github.com/YOUR_USERNAME/cyrus-unspoken-hybrid`.
5. To show the website publicly, open **Settings → Pages → Build and deployment → Deploy from a branch**, select **main** and **/(root)**, then save. After it is published, the site should be at `https://YOUR_USERNAME.github.io/cyrus-unspoken-hybrid/`.

**Important:** GitHub Pages publishes the site publicly even if the repository itself has restricted visibility on supported plans/settings; check your Pages visibility and the demo data first. Pages is optional. You can instead send the professor the repository link and ask them to download `web/hybrid_index.html`.

## Before you send the link

- Check the repository is accessible to the professor (public or invite them as a collaborator to a private repository).
- Confirm `README.md` renders and the web demo works locally or on GitHub Pages.
- Check no secret API tokens or personal feedback transcripts are included.
- Keep the claim precise: the extension **supports** model integration, but the published demonstration is **synthetic**, and has not been evaluated on unseen historical excerpts.
- If the repo is private, do not rely on a GitHub Pages link unless you have explicitly verified access/visibility.

This repository does not contain an explicit software license; decide licensing with original group members before treating it as an open-source release.
