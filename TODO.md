# TODO items

- [x] Change blog title to "A journey of thousand miles"
- [x] Add a skill to sync gh-pages with main and push to it to trigger a
  - [x] If possible, add verification of this step from Github directly (maybe
        via gh CLI tool?)
- [x] Add SEO markup for the blog
- [ ] Add devcontainer to the project and make Claude run from inside it.
  - [x] Currently, the support for devcontainers in Zed is experimental, so it
        won't be of a much benefit
  - [ ] Try adding devcontainer for Claude Code via VS Code and run it from
        there
- [x] Add custom pages (e.g. about-me, projects) deployment
- [x] Replace the `/about/` and `/projects/` stubs with real content — both are
      thin pages that currently say little
- [x] Replace the "← Home" backlink on standalone pages with the unified "Posts
      | Projects | About" header menu shown on every page
- [x] Switch to short URLs for "about", "projects", and "portfolio" pages (without the
      `/pages/` intermediary)
- [ ] Verify the site in Google Search Console and Bing Webmaster Tools, and
      submit `https://vittorius.github.io/sitemap.xml`
- [ ] Core Web Vitals: the `<head>` render-blocks on Google Fonts plus three
      FontAwesome stylesheets, and `minify_html` is off
- [ ] Create a local workflow (script or AI skill or both) that
  - [ ] Checks the current date and specifies it in the article file and renames
        it accordingly
  - [ ] Verifies that all links in the article are not dead
  - [ ] Verifies that the 1st article paragraph comes without a heading (i.e.
        that an article doesn't start with a heading)
  - [x] Generates the OG preview for it using the designated script and
        configures this OG image for this specific article properly
  - [ ] Does all Git branches manipulations: commit to article branch, switch to
        main, merge article branch to main, switch to gh-pages, rebase onto
        main, force push to origin's gh-pages

## "Data Structures Design in Rust" article

- [ ] Style Markdown notes better within the theme palette
- [x] Style inline code snippets better and more emphasized, especially in the
      dark theme
- [x] AI-review the article for consistency of words and overall clarity
