# The one place for the site's store campaign, Tag Manager and search-engine verification.
# Everything else (the store links on every page, /assets/site/medir.js, the verification tags) is
# written from here by lojas.py, which publicar.py runs last. Change a value, run publicar.py again.

# App Store provider token: App Store Connect → App Analytics → Campaigns (Henrique creates it).
# Empty: the App Store links go out without campaign. Filled: every link carries pt + ct + mt=8.
PT = '129355256'

# Google Tag Manager container, e.g. 'GTM-ABC1234' (Henrique creates the account and the container).
# Empty: no Tag Manager and no cookie notice; the page events still queue in dataLayer, and nothing leaves the page.
GTM = ''

# Search engines, for the "HTML tag" method. Leave empty when the domain is verified by DNS instead.
GOOGLE_VERIFICATION = ''   # the content="…" of <meta name="google-site-verification">
BING_VERIFICATION = ''     # the content="…" of <meta name="msvalidate.01">

APP_ID = '6808436578'
PLAY_ID = 'com.riklima.muro.android'
