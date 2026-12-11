const onToggleMenu = () => {
   $(".mobile-menu").toggleClass("is-open");
};

$(".menu-icon-container").on("click", onToggleMenu);
