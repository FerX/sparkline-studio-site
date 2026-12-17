// Discourage simple address harvesting. Keep the written instructions if scripts fail.
(() => {
  const box = document.querySelector("[data-privacy-contact]");
  if (!box) return;
  const button = document.createElement("button");
  button.type = "button";
  button.className = "button small";
  button.textContent = box.dataset.privacyContact;
  button.addEventListener("click", () => {
    const link = document.createElement("a");
    link.textContent = ["fernando", "figaroli"].join("") + "@" + ["gmail", "com"].join(".");
    link.href = "mailto:" + link.textContent;
    link.className = "button small";
    link.style.overflowWrap = "anywhere";
    button.replaceWith(link);
    link.focus();
  });
  box.replaceChildren(button);
})();
