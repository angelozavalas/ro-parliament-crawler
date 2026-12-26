# Team guide

This fork of [romanian-parlamint/crawlers](https://github.com/romanian-parlamint/crawlers) is what our team uses to download transcripts of the Chamber of Deputies plenary sessions from cdep.ro.

Changes from the original:

- Pages are loaded with plain HTTP requests (`framework/core/navigation_requests.py`), so Firefox and Selenium are not needed. To go back to Firefox, set `CRAWLER_BACKEND=selenium`.
- `requirements-min.txt` lists only the four packages the crawler needs.
- The scripts work in Git Bash on Windows as well as on Linux and macOS.
- `smoke_test.sh` crawls one session to check that everything works.
- cdep.ro moved its pages under `/ords/pls/` and now only answers over `https`; the URLs in `framework/core/navigation.py` were updated (December 2026).
- Pages are decoded explicitly (`decode_page`), so Romanian diacritics are saved correctly. cdep.ro uses the cedilla forms *ş ţ*, not the comma forms *ș ț*.
- Crawled data is not committed to git (see "Data" below).

## First-time setup

Windows users run every command in **Git Bash**. Linux and macOS users use their usual terminal, with `python3` instead of `py`.

```bash
git clone -c core.autocrlf=false https://github.com/angelozavalas/ro-parliament-crawler.git
cd ro-parliament-crawler
git remote add upstream https://github.com/romanian-parlamint/crawlers.git

py -m venv .venv
source .venv/Scripts/activate      # Linux/macOS: source .venv/bin/activate
pip install -r requirements-min.txt
export PYTHONUTF8=1                # Romanian diacritics; add it to ~/.bashrc

bash smoke_test.sh 2019-03-04
```

If the last command reports at least one saved session file with sections, the setup works. If `which python` points to `WindowsApps`, turn off the Microsoft Store alias (Settings → Apps → Advanced app settings → App execution aliases) and use `py`.

## Crawling

One session:

```bash
python crawl-lower-house-sessions.py --date 2019-03-04 --output-dir data/sessions
```

Whole years (for example 2016–2020):

```bash
bash crawl-lower-house-sessions.sh 2016 2020
```

Crawl a few sessions before whole years, and do not lower the pause between requests: cdep.ro is a public institution's website.

## Data

Crawled files go to `data/`, which is ignored by git: thousands of JSON files would make the repository slow and large. Small examples for tests and documentation go to `data/sample/`, which is committed.

To share a full crawl, zip it (`data/sessions-2016-2020.zip`) and attach it to a GitHub Release of this fork (Releases → Draft a new release), or put it in the team's shared drive. Write down in the release notes the dates crawled and the commit used.

## Working together

1. Update your copy: `git checkout main && git pull`.
2. Make a branch for each change: `git checkout -b <short-name>`.
3. Commit, then `git push -u origin <short-name>`.
4. Open a pull request on GitHub. **Set the base repository to our fork**, not `romanian-parlamint/crawlers` (GitHub picks the original by default).
5. Another team member reviews it, then it is merged into `main`.

Git 2.23 and later also offer `git switch main` and `git switch -c <short-name>`, which do the same thing. Older versions only have `git checkout`.

## Getting updates from the original repository

```bash
git fetch upstream
git checkout main
git merge upstream/main
git push
```

## Decisions

- The corpus starts with the first sitting of the 1996–2000 legislature, on 22 Nov. 1996 (cdep.ro, session ids=681: https://www.cdep.ro/ords/pls/steno/steno2015.sumar?ids=681&idl=1). Affiliations are crawled from leg=1996 onwards.
