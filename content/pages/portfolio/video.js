// The poster doubles as a direct YouTube link when JavaScript is unavailable.
for (const poster of document.querySelectorAll("a[data-video]")) {
  poster.addEventListener("click", (event) => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();

    const player = document.createElement("iframe");
    player.src = `https://www.youtube-nocookie.com/embed/${poster.dataset.video}?playsinline=1&autoplay=1`;
    player.title = poster.getAttribute("aria-label");
    player.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
    player.allowFullscreen = true;
    player.referrerPolicy = "strict-origin-when-cross-origin";
    poster.replaceWith(player);
    player.focus();
  });
}
