(function () {
  "use strict";

  var shareRoot = document.querySelector(".post-share");
  if (!shareRoot) {
    return;
  }

  var pageUrl = window.location.origin + window.location.pathname;
  var pageTitle = document.title.replace(/｜我的文章$/, "");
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

  if (nativeButton) {
    if (navigator.share) {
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
})();
