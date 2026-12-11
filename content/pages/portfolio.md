+++
title = "Portfolio"
path = "portfolio"
template = "portfolio.html"
description = "Viktor Zahorodnii’s engineering portfolio, with architectures, demos, and results from Settings Sync, Lox Interpreter, Mailtrap, and Amazing Discoveries."

[extra]
html_title = "Viktor Zahorodnii portfolio"
og_title = "Viktor Zahorodnii portfolio"
og_site_name = "Viktor Zahorodnii portfolio"
twitter_title = "Viktor Zahorodnii portfolio"
og_image = "og/portfolio.png"
og_image_alt = "Portrait of Viktor Zahorodnii, Senior Rust Software Engineer. Turning Complexity into Reliable Systems."
+++

<section class="slide cover">
<h1>Viktor Zahorodnii</h1>
<figure class="portrait"><img src="/pages/portfolio/viktor.jpg" width="1365" height="1365" alt="Viktor Zahorodnii"></figure>
<div class="intro">
<p>I’m a senior software engineer with 19 years of experience, now specializing in Rust for developer tools, AI infrastructure, and performance-critical systems.</p>
<p class="career-summary">Throughout my career, I’ve worked with plenty of technologies and in many roles: a developer, a project researcher and starter, a tech lead.</p>
<p>I’m comfortable with owning the entire lifecycle from requirements to production support.</p>
<p class="contact-label">Contact me</p>
<div class="socials">
<a href="https://www.linkedin.com/in/vittorius/" target="_blank" rel="noopener" aria-label="LinkedIn"><img class="icon" src="/pages/portfolio/linkedin.svg" alt=""></a>
<a href="mailto:post.vittorius@gmail.com" aria-label="Email Viktor"><img class="icon" src="/pages/portfolio/email.svg" alt=""></a>
<a href="https://vittorius.dev/" aria-label="Personal website"><img class="icon" src="/pages/portfolio/web.svg" alt=""></a>
<a href="https://github.com/vittorius/" target="_blank" rel="noopener" aria-label="GitHub"><img class="icon" src="/pages/portfolio/github.svg" alt=""></a>
</div>
</div>
</section>

<section class="slide project-index">
<h2>Projects</h2>
<ol>
<li><a href="#settings-sync"><span>01</span>Settings Sync</a></li>
<li><a href="#lox-interpreter"><span>02</span>Lox Interpreter</a></li>
<li><a href="#mailtrap"><span>03</span>Mailtrap</a></li>
<li><a href="#amazing-discoveries"><span>04</span>Amazing Discoveries</a></li>
</ol>
</section>

<section class="slide case-study" id="settings-sync">
<header class="slide-header"><h2>Settings Sync</h2><p><a href="https://github.com/vittorius/zed-settings-sync" target="_blank" rel="noopener"><img class="icon" src="/pages/portfolio/github.svg" alt="">vittorius/zed-settings-sync</a></p></header>
<div class="cards three">
<div class="card">
<img class="icon" src="/pages/portfolio/problem.svg" alt="">
<h3>Problem</h3>
<p><a href="https://zed.dev/" target="_blank" rel="noopener">Zed text editor</a> does not have built-in functionality to sync settings into the cloud. It would be very useful to have it for backup or multi-machine workspace setup. This feature <a href="https://github.com/zed-industries/zed/discussions/6569" target="_blank" rel="noopener">is being requested</a> since 2023 but is still underway.</p>
</div>
<div class="card">
<img class="icon" src="/pages/portfolio/idea.svg" alt="">
<h3>Idea</h3>
<p>I have decided to build such a synchronization <a href="https://github.com/vittorius/zed-settings-sync" target="_blank" rel="noopener">on my own</a>. Since it would be a huge change for the main codebase, I decided to explore the Zed extensions path. Due to pretty limited capabilities of extensions in Zed, some workarounds were used to provide the desired functionality, inspired by some <a href="https://zed.dev/extensions/discord-presence" target="_blank" rel="noopener">prior art</a>.</p>
</div>
<div class="card">
<img class="icon" src="/pages/portfolio/result.svg" alt="">
<h3>Result</h3>
<p>I have implemented this Zed extension. Although it <a href="https://github.com/zed-industries/extensions/pull/4557" target="_blank" rel="noopener">was not accepted</a> by Zed team because of the workarounds used, it got 30+ stars on GitHub and I use it myself on a daily basis. It was a great exercise in async Rust and open-source contribution process.</p>
</div>
</div>
</section>

<section class="slide architecture">
<header class="slide-header"><h2>Settings Sync</h2><p>Architecture</p></header>
<a class="zoom" href="/pages/portfolio/settings-sync-architecture.png" aria-label="Open full-size image: Settings Sync sequence diagram showing the editor, synchronization task, and GitHub API"><img loading="lazy" src="/pages/portfolio/settings-sync-architecture.png" width="2048" height="1176" alt="Settings Sync sequence diagram showing the editor, synchronization task, and GitHub API"></a>
</section>

<section class="slide demo">
<header class="slide-header"><h2>Settings Sync</h2><p>Demo video</p></header>
<figure class="video">
<div class="video-frame">
<a class="play" href="https://www.youtube.com/watch?v=oFc3hda-fiQ" target="_blank" rel="noopener" data-video="oFc3hda-fiQ" aria-label="Play the Settings Sync demo">
<img src="/pages/portfolio/settings-sync-demo.png" alt="" width="1496" height="929" loading="lazy">
</a>
</div>
<figcaption><a href="https://www.youtube.com/watch?v=oFc3hda-fiQ" target="_blank" rel="noopener">Watch on YouTube</a></figcaption>
</figure>
</section>

<section class="slide case-study" id="lox-interpreter">
<header class="slide-header"><h2>Lox Interpreter</h2><p><a href="https://github.com/vittorius/lox-interpreter-rs" target="_blank" rel="noopener"><img class="icon" src="/pages/portfolio/github.svg" alt="">vittorius/lox-interpreter-rs</a></p></header>
<div class="cards three">
<div class="card">
<img class="icon" src="/pages/portfolio/problem.svg" alt="">
<h3>Problem</h3>
<p>While preparing for a Rust role at the future job, I realized that I to get hands-on experience with Rust data structures design, lifetimes, references, and ownership. And in general, more practical experience in writing non-trivial Rust code.</p>
</div>
<div class="card">
<img class="icon" src="/pages/portfolio/idea.svg" alt="">
<h3>Idea</h3>
<p>Because I was always interested in the development tools topic, writing an interpreter seemed to be a perfect fit for my purposes. It’s a moderate-sized project to dive in, there is an excellent book <a href="https://craftinginterpreters.com/" target="_blank" rel="noopener">Crafting Interpreters</a> to get familiar with the topic, and there’s an outstanding guidance from <a href="https://codecrafters.io/" target="_blank" rel="noopener">CodeCrafters</a> served as challenges with a leaderboard.</p>
</div>
<div class="card">
<img class="icon" src="/pages/portfolio/result.svg" alt="">
<h3>Result</h3>
<p>I’ve implemented the Lox programming language interpreter in Rust, all by hand. To make it more attractive and approachable, I gave it a true REPL with the help of <strong><code>crossterm</code></strong> and <strong><code>rustyline</code></strong> libraries. Some unit tests and the REPL code were written in collaboration with Claude Code.</p>
</div>
</div>
</section>

<section class="slide preview">
<header class="slide-header"><h2>Lox Interpreter</h2><p>REPL preview</p></header>
<div class="split">
<a class="zoom" href="/pages/portfolio/lox-repl.png" aria-label="Open full-size image: Lox terminal session with highlighted input and evaluation results"><img loading="lazy" src="/pages/portfolio/lox-repl.png" width="945" height="784" alt="Lox terminal session with highlighted input and evaluation results"></a>
<div>
<p>The <a href="https://craftinginterpreters.com/" target="_blank" rel="noopener">Crafting Interpreters</a> book contains a bunch of challenges that extend the default functionality of the interpreter. I’ve implemented some of them gated behind Cargo features. The most notable are:</p>
<ul>
<li>required initialization of variables</li>
<li>errors on unused variables</li>
<li>anonymous functions (lambdas)</li>
<li>reading user input</li>
</ul>
</div>
</div>
</section>

<section class="slide flow">
<header class="slide-header"><h2>Lox Interpreter</h2><p>Running the source file</p></header>
<a class="zoom" href="/pages/portfolio/lox-file-flow.png" aria-label="Open full-size image: Sequence diagram tracing a Lox file through scanning, parsing, resolving, and interpretation"><img loading="lazy" src="/pages/portfolio/lox-file-flow.png" width="2048" height="1197" alt="Sequence diagram tracing a Lox file through scanning, parsing, resolving, and interpretation"></a>
</section>

<section class="slide flow">
<header class="slide-header"><h2>Lox Interpreter</h2><p>Running the REPL</p></header>
<a class="zoom" href="/pages/portfolio/lox-repl-flow.png" aria-label="Open full-size image: Sequence diagram tracing a line of interactive input through the Lox REPL"><img loading="lazy" src="/pages/portfolio/lox-repl-flow.png" width="2048" height="1197" alt="Sequence diagram tracing a line of interactive input through the Lox REPL"></a>
</section>

<section class="slide demo">
<header class="slide-header"><h2>Lox Interpreter</h2><p>Demo video</p></header>
<figure class="video">
<div class="video-frame">
<a class="play" href="https://www.youtube.com/watch?v=OP9GbfoIkjU" target="_blank" rel="noopener" data-video="OP9GbfoIkjU" aria-label="Play the Lox Interpreter demo">
<img src="/pages/portfolio/lox-demo.png" alt="" width="1568" height="766" loading="lazy">
</a>
</div>
<figcaption><a href="https://www.youtube.com/watch?v=OP9GbfoIkjU" target="_blank" rel="noopener">Watch on YouTube</a></figcaption>
</figure>
</section>

<section class="slide mailtrap" id="mailtrap">
<header class="slide-header"><h2>Mailtrap</h2><p><a href="https://mailtrap.io" target="_blank" rel="noopener"><img class="icon" src="/pages/portfolio/link.svg" alt="">mailtrap.io</a></p></header>
<div class="split">
<div>
<p>Mailtrap products:</p>
<ul>
<li>Email Sending</li>
<li>Email Sandbox</li>
<li>Email Marketing</li>
</ul>
</div>
<a class="zoom" href="/pages/portfolio/mailtrap-dashboard.png" aria-label="Open full-size image: Mailtrap dashboard with sending metrics, templates, and delivery charts"><img loading="lazy" src="/pages/portfolio/mailtrap-dashboard.png" width="2048" height="1437" alt="Mailtrap dashboard with sending metrics, templates, and delivery charts"></a>
</div>
</section>

<section class="slide products">
<header class="slide-header"><h2>Mailtrap</h2><p><a href="https://mailtrap.io" target="_blank" rel="noopener"><img class="icon" src="/pages/portfolio/link.svg" alt="">mailtrap.io</a></p></header>
<div class="product-grid">
<div class="card">
<h3><img class="icon" src="/pages/portfolio/sending.svg" alt="">Email sending</h3>
<ul>
<li>RESTful Email API and SMTP for reliable email sending</li>
<li>Infrastructure with high deliverability rates by design</li>
<li>Actionable in-depth analytics to control key email metrics</li>
</ul>
</div>
<div class="card">
<h3><img class="icon" src="/pages/portfolio/sandbox.svg" alt="">Email sandbox</h3>
<ul>
<li>Capture SMTP traffic from staging and dev environments</li>
<li>Automate test flows and scenarios with flexible API</li>
<li>Analyze email content for spam score and validate HTML/CSS</li>
</ul>
</div>
<div class="card">
<h3><img class="icon" src="/pages/portfolio/marketing.svg" alt="">Email marketing</h3>
<p>Create, schedule, and send impactful email marketing campaigns that make a difference for you and your customers.</p>
</div>
</div>
</section>

<section class="slide case-study">
<header class="slide-header"><h2>Mailtrap</h2><p>Email campaigns feature</p></header>
<div class="cards two">
<div class="card">
<img class="icon" src="/pages/portfolio/problem.svg" alt="">
<h3>Problem</h3>
<p>Mailtrap has started as test email inbox service for developers. Later, it evolved into a transactional email service. And finally, it entered the email marketing space.</p>
<p>The ability to <strong>create and send email campaigns</strong> was the first and foremost functionality to implement.</p>
</div>
<div class="card">
<img class="icon" src="/pages/portfolio/idea.svg" alt="">
<h3>Solution</h3>
<p>Together with my squad of engineers, product manager, and designer, I have implemented the email campaigns sending feature, full-stack. I have designed the data model and built the data storage for marketing contacts. I’ve integrated it with the existing sending microservices backend.</p>
</div>
</div>
</section>

<section class="slide results">
<header class="slide-header"><h2>Mailtrap</h2><p>Email campaigns feature</p></header>
<div class="result-grid">
<div>
<h3>Results</h3>
<p>The email campaigns feature was successfully implemented and started to bring value to the product immediately.</p>
<p><strong>Within first 3 months:</strong></p>
</div>
<dl>
<div><dt>60+</dt><dd>Customers started using campaigns</dd></div>
<div><dt>1.6M+</dt><dd>Contacts were imported</dd></div>
</dl>
</div>
</section>

<section class="slide platform" id="amazing-discoveries">
<header class="slide-header"><h2>Amazing Discoveries</h2><p><a href="https://adtv.watch" target="_blank" rel="noopener"><img class="icon" src="/pages/portfolio/link.svg" alt="">adtv.watch</a></p></header>
<a class="zoom" href="/pages/portfolio/amazing-discoveries.jpg" aria-label="Open full-size image: Amazing Discoveries video library with featured videos and category navigation"><img loading="lazy" src="/pages/portfolio/amazing-discoveries.jpg" width="2048" height="1110" alt="Amazing Discoveries video library with featured videos and category navigation"></a>
</section>

<section class="slide case-study">
<header class="slide-header"><h2>Amazing Discoveries</h2><p>Content delivery platform</p></header>
<div class="cards two platform-story">
<div class="card">
<img class="icon" src="/pages/portfolio/problem.svg" alt="">
<h3>Problem</h3>
<p>Amazing Discoveries team was in the need of modernizing their content platform, last updated in 2012. They needed a slick Netflix-like look, the ability to easily upload and serve tens of videos per month, and have a convenient admin panel for that.</p>
</div>
<div class="card">
<img class="icon" src="/pages/portfolio/idea.svg" alt="">
<h3>Solution</h3>
<p>I was in charge of the project initial research and kick-off.</p>
<p>The new platform had to be developed from scratch, by picking the right technologies and maintaining the right balance between the cost and the speed of implementation.</p>
<p>A Rails-based CMS with some tweaks was suggested as the admin panel, Azure Media Services did the video storage and encoding job, and the rich UI was implemented using a custom paid design template.</p>
</div>
</div>
</section>

<section class="slide results">
<header class="slide-header"><h2>Amazing Discoveries</h2><p>Content delivery platform</p></header>
<div class="result-grid">
<div>
<h3>Results</h3>
<p>The new platform was successfully implemented and all the existing video content was migrated to the new system. New content is being published there up to this day.</p>
<p>Video content is served across all platforms and browsers, desktop and mobile.</p>
</div>
<dl>
<div><dt>1,600+</dt><dd>Videos were migrated from the old platform</dd></div>
<div><dt>&lt; 5 min</dt><dd>Video encoding time till ready to serve</dd></div>
</dl>
</div>
</section>

<section class="slide closing">
<div>
<h2>Thanks!</h2>
<p><strong>Let’s get in touch!</strong></p>
<p>Visit my social networks or send me an email</p>
<div class="socials">
<a href="https://www.linkedin.com/in/vittorius/" target="_blank" rel="noopener" aria-label="LinkedIn"><img class="icon" src="/pages/portfolio/linkedin.svg" alt=""></a>
<a href="mailto:post.vittorius@gmail.com" aria-label="Email Viktor"><img class="icon" src="/pages/portfolio/email.svg" alt=""></a>
<a href="https://vittorius.dev/" aria-label="Personal website"><img class="icon" src="/pages/portfolio/web.svg" alt=""></a>
<a href="https://github.com/vittorius/" target="_blank" rel="noopener" aria-label="GitHub"><img class="icon" src="/pages/portfolio/github.svg" alt=""></a>
</div>
</div>
</section>
