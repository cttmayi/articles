(function () {
  "use strict";

  // Shared article behavior: sharing and click-to-enlarge images.

  function initShare() {
    var shareRoot = document.querySelector(".post-share");
    if (!shareRoot) {
      return;
    }

    var pageUrl = window.location.href.split("#")[0].split("?")[0];
    var ogTitle = document.querySelector('meta[property="og:title"]');
    var heading = document.querySelector("h1");
    var pageTitle = (
      (ogTitle && ogTitle.content) ||
      (heading && heading.textContent.trim()) ||
      document.title.split("｜")[0]
    ).trim();
    var nativeButton = shareRoot.querySelector("[data-share-native]");
    var copyButton = shareRoot.querySelector("[data-share-copy]");
    var status = shareRoot.querySelector("[data-share-status]");
    var qrHost = shareRoot.querySelector("[data-share-qr]");
    var statusTimer;

    function showStatus(message) {
      if (!status) {
        return;
      }
      status.textContent = message;
      window.clearTimeout(statusTimer);
      statusTimer = window.setTimeout(function () {
        status.textContent = "";
      }, 2400);
    }

    function copyWithSelection(text) {
      var input = document.createElement("textarea");
      input.value = text;
      input.setAttribute("readonly", "");
      input.style.position = "fixed";
      input.style.opacity = "0";
      document.body.appendChild(input);
      input.select();
      var copied = false;
      try {
        copied = document.execCommand("copy");
      } catch (error) {
        copied = false;
      }
      document.body.removeChild(input);
      return copied;
    }

    function copyLink() {
      if (navigator.clipboard && window.isSecureContext) {
        return navigator.clipboard.writeText(pageUrl).then(
          function () {
            return true;
          },
          function () {
            return copyWithSelection(pageUrl);
          }
        );
      }
      return Promise.resolve(copyWithSelection(pageUrl));
    }

    if (nativeButton && navigator.share) {
      nativeButton.hidden = false;
      nativeButton.addEventListener("click", function () {
        navigator
          .share({ title: pageTitle, url: pageUrl })
          .then(function () {
            showStatus("已打开分享");
          })
          .catch(function (error) {
            if (error && error.name === "AbortError") {
              return;
            }
            copyLink().then(function (copied) {
              showStatus(copied ? "已复制文章链接" : "复制失败，请手动复制地址栏链接");
            });
          });
      });
    }

    if (copyButton) {
      copyButton.addEventListener("click", function () {
        copyLink().then(function (copied) {
          showStatus(copied ? "已复制文章链接" : "复制失败，请手动复制地址栏链接");
          if (copied) {
            copyButton.textContent = "已复制";
            window.setTimeout(function () {
              copyButton.textContent = "复制链接";
            }, 1800);
          }
        });
      });
    }

    if (qrHost && window.qrcode) {
      try {
        var qr = window.qrcode(0, "M");
        qr.addData(pageUrl);
        qr.make();
        qrHost.innerHTML = qr.createSvgTag({
          cellSize: 4,
          margin: 2,
          scalable: true,
          alt: "打开本文的二维码",
          title: "本文链接二维码"
        });
      } catch (error) {
        if (qrHost.parentElement) {
          qrHost.parentElement.hidden = true;
        }
      }
    }
  }

  function initLightbox() {
    var images = Array.prototype.slice
      .call(document.querySelectorAll(".post img"))
      .filter(function (image) {
        return (
          !image.closest("a") &&
          !image.closest(".post-share") &&
          !image.hasAttribute("data-no-lightbox")
        );
      });

    if (!images.length) {
      return;
    }

    var lightbox = document.createElement("div");
    lightbox.className = "image-lightbox";
    lightbox.hidden = true;
    lightbox.setAttribute("role", "dialog");
    lightbox.setAttribute("aria-modal", "true");
    lightbox.setAttribute("aria-label", "图片查看器");

    var closeButton = document.createElement("button");
    closeButton.type = "button";
    closeButton.className = "image-lightbox-close";
    closeButton.setAttribute("aria-label", "关闭图片查看器");
    closeButton.textContent = "×";

    var previousButton = document.createElement("button");
    previousButton.type = "button";
    previousButton.className = "image-lightbox-nav image-lightbox-previous";
    previousButton.setAttribute("aria-label", "上一张图片");
    previousButton.textContent = "‹";

    var nextButton = document.createElement("button");
    nextButton.type = "button";
    nextButton.className = "image-lightbox-nav image-lightbox-next";
    nextButton.setAttribute("aria-label", "下一张图片");
    nextButton.textContent = "›";

    var frame = document.createElement("figure");
    frame.className = "image-lightbox-frame";

    var enlargedImage = document.createElement("img");
    enlargedImage.className = "image-lightbox-image";
    enlargedImage.draggable = false;

    var caption = document.createElement("figcaption");
    caption.className = "image-lightbox-caption";
    caption.hidden = true;

    var counter = document.createElement("p");
    counter.className = "image-lightbox-counter";
    counter.setAttribute("aria-live", "polite");

    frame.appendChild(enlargedImage);
    frame.appendChild(caption);
    lightbox.appendChild(closeButton);
    lightbox.appendChild(previousButton);
    lightbox.appendChild(frame);
    lightbox.appendChild(nextButton);
    lightbox.appendChild(counter);
    document.body.appendChild(lightbox);

    if (images.length < 2) {
      previousButton.hidden = true;
      nextButton.hidden = true;
    }

    var activeIndex = 0;
    var lastFocused = null;
    var touchStartX = null;
    var touchStartY = null;

    function getCaption(image) {
      var figure = image.closest("figure");
      var source = figure ? figure.querySelector("figcaption") : null;
      return source ? source.textContent.replace(/\s+/g, " ").trim() : "";
    }

    function showImage(index) {
      activeIndex = (index + images.length) % images.length;
      var sourceImage = images[activeIndex];
      var captionText = getCaption(sourceImage);

      enlargedImage.src = sourceImage.currentSrc || sourceImage.src;
      enlargedImage.alt = sourceImage.alt || "";
      caption.textContent = captionText;
      caption.hidden = !captionText;
      counter.textContent = images.length > 1 ? activeIndex + 1 + " / " + images.length : "";
      counter.hidden = images.length < 2;
    }

    function openLightbox(index) {
      lastFocused = document.activeElement;
      showImage(index);
      lightbox.hidden = false;
      document.body.classList.add("lightbox-open");
      closeButton.focus();
    }

    function closeLightbox() {
      if (lightbox.hidden) {
        return;
      }
      lightbox.hidden = true;
      document.body.classList.remove("lightbox-open");
      if (lastFocused && document.contains(lastFocused)) {
        lastFocused.focus();
      }
    }

    lightbox.addEventListener("click", function (event) {
      if (event.target === lightbox) {
        closeLightbox();
      }
    });

    closeButton.addEventListener("click", closeLightbox);
    previousButton.addEventListener("click", function () {
      showImage(activeIndex - 1);
    });
    nextButton.addEventListener("click", function () {
      showImage(activeIndex + 1);
    });

    document.addEventListener("keydown", function (event) {
      if (lightbox.hidden) {
        return;
      }

      if (event.key === "Escape") {
        event.preventDefault();
        closeLightbox();
        return;
      }

      if (event.key === "ArrowLeft" && images.length > 1) {
        event.preventDefault();
        showImage(activeIndex - 1);
        return;
      }

      if (event.key === "ArrowRight" && images.length > 1) {
        event.preventDefault();
        showImage(activeIndex + 1);
        return;
      }

      if (event.key === "Tab") {
        var focusable = [closeButton, previousButton, nextButton].filter(function (button) {
          return !button.hidden;
        });
        var first = focusable[0];
        var last = focusable[focusable.length - 1];

        if (event.shiftKey && document.activeElement === first) {
          event.preventDefault();
          last.focus();
        } else if (!event.shiftKey && document.activeElement === last) {
          event.preventDefault();
          first.focus();
        }
      }
    });

    lightbox.addEventListener(
      "touchstart",
      function (event) {
        if (event.touches.length !== 1) {
          touchStartX = null;
          touchStartY = null;
          return;
        }
        touchStartX = event.touches[0].clientX;
        touchStartY = event.touches[0].clientY;
      },
      { passive: true }
    );

    lightbox.addEventListener(
      "touchend",
      function (event) {
        if (touchStartX === null || touchStartY === null || images.length < 2) {
          return;
        }
        var touch = event.changedTouches[0];
        var deltaX = touch.clientX - touchStartX;
        var deltaY = touch.clientY - touchStartY;
        touchStartX = null;
        touchStartY = null;

        if (Math.abs(deltaX) > 50 && Math.abs(deltaX) > Math.abs(deltaY) * 1.5) {
          showImage(deltaX < 0 ? activeIndex + 1 : activeIndex - 1);
        }
      },
      { passive: true }
    );

    images.forEach(function (image, index) {
      var alt = (image.alt || "").trim();
      var shortAlt = alt.length > 100 ? alt.slice(0, 100) + "…" : alt;

      image.classList.add("is-zoomable");
      image.tabIndex = 0;
      image.setAttribute("role", "button");
      image.setAttribute("aria-haspopup", "dialog");
      image.setAttribute("aria-label", shortAlt ? "放大图片：" + shortAlt : "放大图片");

      image.addEventListener("click", function () {
        openLightbox(index);
      });

      image.addEventListener("keydown", function (event) {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          openLightbox(index);
        }
      });
    });
  }

  initShare();
  initLightbox();
})();
