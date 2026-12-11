const youtubeOrigin = "https://www.youtube-nocookie.com";

// Some mobile emulators give a cross-origin iframe a viewport smaller than
// its CSS box. Compare both axes before compensating for that scale.
function fitYouTubeViewport(frame, size) {
  if (!size?.width || !size.height) return;
  const bounds = frame.getBoundingClientRect();
  const scale = bounds.width / size.width;
  if (scale <= 1.02 || Math.abs(scale - bounds.height / size.height) > 0.06) return;
  frame.style.width = frame.style.height = scale * 100 + "%";
  return true;
}

function watchPlayerSize(frame) {
  const send = (message) => frame.contentWindow.postMessage(
    JSON.stringify({ ...message, id: frame.id, channel: "widget" }), youtubeOrigin
  );
  const listen = () => send({ event: "listening" });
  const command = (func, args = []) => send({ event: "command", func, args });
  let toggle;
  let playing = false;
  window.addEventListener("message", (event) => {
    if (event.origin !== youtubeOrigin || event.source !== frame.contentWindow) return;
    let message;
    try {
      message = JSON.parse(event.data);
    } catch {
      return;
    }
    if (message?.event === "readyToListen") listen();
    if (message?.event === "initialDelivery" && !toggle && fitYouTubeViewport(frame, message.info?.size)) {
      // Keep playback reachable even when emulated touch coordinates inside
      // the cross-origin frame use a different scale from the visible controls.
      toggle = document.createElement("button");
      toggle.type = "button";
      toggle.setAttribute("aria-controls", frame.id);
      toggle.addEventListener("click", () => command(playing ? "pauseVideo" : "playVideo"));
      frame.closest("figure").querySelector("figcaption").prepend(toggle);
      command("addEventListener", ["onStateChange"]);
    }
    if (toggle) {
      const state = message?.event === "onStateChange" ? message.info : message?.info?.playerState;
      if (typeof state === "number") playing = state === 1 || state === 3;
      toggle.textContent = playing ? "Pause video" : "Play video";
    }
  });
  frame.addEventListener("load", listen);
}

// The poster doubles as a direct YouTube link when JavaScript is unavailable.
for (const poster of document.querySelectorAll("a[data-video]")) {
  poster.addEventListener("click", (event) => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();

    const player = document.createElement("iframe");
    player.id = `demo-${poster.dataset.video}`;
    player.src = `${youtubeOrigin}/embed/${poster.dataset.video}?playsinline=1&autoplay=1&enablejsapi=1&origin=${encodeURIComponent(location.origin)}`;
    player.title = poster.getAttribute("aria-label");
    player.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
    player.allowFullscreen = true;
    player.referrerPolicy = "strict-origin-when-cross-origin";
    watchPlayerSize(player);
    poster.replaceWith(player);
    player.focus();
  });
}
