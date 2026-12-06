PATCH 2026-12-06-resources1: two new pages, new files only
Collaborative Architecture website (collaborativearchitecture.com)

WHAT THIS IS
Two new pages:
  /resources/                          Resources
  /resources/collaborative-methods/    Collaborative Methods
with their own stylesheet, script and pictures. 17 files, 1001 KB in all.

THIS PATCH ADDS FILES. IT REPLACES NOTHING.
No existing page, script, stylesheet, picture, .htaccess, nginx or Cloudflare setting is changed. Every file name below is new.
If your upload tool asks to overwrite a file, stop and tell the studio: that would mean the live site differs from what we expect.

HOW TO UPLOAD
1. Copy the contents of the "upload" folder into the site's web root, keeping the folders:
     upload/resources/  ->  <web root>/resources/         (new folder)
     upload/assets/     ->  <web root>/assets/            (2 new files beside the existing ones)
     upload/img/        ->  <web root>/img/               (new folder img/resources/, and 1 new file in img/share/)
2. No server restart, no configuration change and no cache purge is needed: the addresses are new.

CHECK AFTER THE UPLOAD
  https://collaborativearchitecture.com/resources/                         opens, white and red halves, "Collaborative Methods" link
  https://collaborativearchitecture.com/resources/collaborative-methods/   opens on a red cover, the rings of the diagram turn slowly
  https://collaborativearchitecture.com/resources/index.md                 opens as plain text
  https://collaborativearchitecture.com/                                   unchanged
  In the browser console of the two new pages there must be no error, and no Content-Security-Policy message.
  The pages use the site's own /fonts/ca-fonts.css, /img/logo-224.png, /favicon.ico and /apple-touch-icon.png, as /design-snippet/ does.

NOT IN THIS PATCH (will come in a later one)
  The "Resources" entry in the site's menu and on the Home page, and the two addresses in sitemap.xml, llms.txt and llms-full.txt.
  Until then the pages are reached by their addresses only.

TO UNDO
Delete the files listed below. Nothing else was touched.

FILES (size in bytes, SHA-256)
  assets/resources.6c713e20ebf9.js
      6809  6c713e20ebf94ef9778b796ed7033165e76fd55528aa7cb5a4a981f115733009
  assets/resources.c60cb7beda82.css
      14588  c60cb7beda823ef306abc6eeaa94ad818b21ae20d239e31d48d1f7d8ac48c339
  img/resources/collaborative.webp
      87878  ba9b422f64b55b4af5f5095751b48903d5d4b183deb980d50543b40109418044
  img/resources/cp-bgrt.webp
      88186  f657afd5941ece49d57375f6aa939d69e47886ee3cce90e35eaf67227f45feba
  img/resources/cp-millerknoll.webp
      132876  5e33b8c6b29c7ca28b4a23e040732faa41de6b37615d381220adcde52e3ea343
  img/resources/cp-stacked.webp
      55800  4e6d4df9df530d24a6bba4d03a8d431970f3d7653d619ee8218a878786f7588c
  img/resources/innovative.webp
      108976  bd2c9037557336982aac1a88ddfe8753a377b0e80b50444dde0dbaeff325cb8f
  img/resources/performative.webp
      39644  de77b424088545fb0a9d95f3b370a6c3c9bf6e6b6a04c30df4c3e4f123bb1349
  img/resources/pv-bay.webp
      59162  60498ffec9cd0e5b192c4ccb2d0b1cff9eb49ed6c62f90bb7337de193deabc4a
  img/resources/pv-cantilevers.webp
      72958  03b804f76f5c09ae8a5ff840b3ef6e6294c455c14d4ea8a829ebfda1f6f93a21
  img/resources/pv-parallel.webp
      137708  98a80813d091f5be7b9ccbae2cf89039a5cec404d703dd6d19ef39ed1b7861aa
  img/resources/responsive.webp
      74746  e5aee69b85da9e7efb5d44a50118f81af703fe46877dc72799695706ba8e1c82
  img/share/collaborative-methods.jpg
      73488  e5a79635fdd771bfa9d49bde80e180536da6e95b1d8f9dab6981e2c4d99578ab
  resources/collaborative-methods/index.html
      57763  2936e6179790224ae0f6bbb1d80397022cd7d78ae9d098e94e5725bfa51c56e7
  resources/collaborative-methods/index.md
      6090  1c4497caed1b06ca0eb66bcf669e870df11c265cc80d97bd5bf57d6cebafad23
  resources/index.html
      7085  3cba231b1538693f82129efe5dbf257893d3b36ce041a941e86b2b11258c1cdb
  resources/index.md
      1371  9d0e11b864ca3eecf0f0e20ffa4e7714a8ef0ae588b4ea1a259ac7974421b1fa
