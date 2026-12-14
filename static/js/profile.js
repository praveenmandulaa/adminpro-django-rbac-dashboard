const savedProfileTheme = document.getElementById('saved-profile-theme');
if (savedProfileTheme) {
 const theme = savedProfileTheme.dataset.theme;
 if (['light','dark'].includes(theme)) {
  try { localStorage.setItem('adminpro-theme',theme); } catch(e) {}
  document.documentElement.dataset.theme=theme;
  document.dispatchEvent(new Event('adminpro:themechange'));
 }
}
