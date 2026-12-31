# Not my song: project notes

Read this first. It is the living record of the project. Update it in the same commit as any change that makes it untrue. This repository is public, so put no private details here.

## What it is

A phone-friendly web game in the spirit of music timeline card games. Live at https://owadestig.github.io/not-my-song/

- Each player adds a Spotify playlist.
- On your turn a mystery song plays. You place it on your own timeline by year.
- Right: you keep the card. Wrong: it is discarded. First to 5, 7 or 10 cards wins.

## Rules that must hold

1. **Nobody is dealt a song from their own playlist, with one exception:** a song that every player has can go to anyone, so it isn't lost. A song shared by some players goes to someone who doesn't have it.
2. **No song comes up twice in a game**, whoever's playlists it is in. Songs match on title and first artist, ignoring version notes such as "Remastered 2011", because Spotify gives one song several IDs. The earliest year wins.
3. The game never shows the title, artist or year before the guess is locked in.
4. The player whose turn it is can place the song while it is playing. Never wait for Spotify's reply before opening the timeline.
5. Two to six players. Six preset colours, each used once: blue, pink, teal, purple, orange, brown. Green and red mean right and wrong, so they are not player colours.
6. Right or wrong must be obvious at a glance, without being oversized: whole screen green or red, tick or cross, some confetti when right. The song appears once, between the two cards it belongs between, also when the guess was wrong.
7. If a song never started, there is always a way back while placing it: tapping the small record grows it into the full record page, with play and swap. This never costs the turn or the chosen spot. "Swap song" is only a failsafe and stays unlimited. No extra buttons for this on the timeline.
8. Keep the turn screen uncluttered: the current player shows name and score, everyone else a small box with colour, first letter and score. The top says whose turn it is, name in their colour; the bar at the bottom is the only place that says what to do next, and keeps the same size when it turns into "Lock it in". It is one line, never a name. Instructions live in "How to play" before the game, not on the turn screen.
9. Most players use iPhones with rounded screens. Anything at the bottom edge is a full-bleed colour (the current player's), with buttons as pills well inside the corners and the safe area. The bar hides while someone types, because the iPhone keyboard pushes it up over the form.
10. Spotify playlist links are the only way to add songs, and the Spotify app is the only way songs play. No files, pasted lists, samples, DJ mode or in-page player: the owner had them removed.
11. Connecting Spotify comes first: until then the start page offers nothing else. Once connected, it is one small line at the very bottom.
12. The start page's bottom bar holds "Start game", or one line saying what is still missing. No other button looks like it. Instructions belong in "How to play", not beside the controls.
13. Removing a player and skipping a turn can be undone for a few seconds.
14. The start page shows the version number, so the owner can see when GitHub has redeployed.

## Game settings

A collapsed panel on the start page. A normal game must still start without opening it. Only the first is on by default.

- **Spread out the years:** when dealing, every year is as likely as any other, and years close to the player's own cards are rarer. It exists because a playlist with only songs from 2022 to 2024 made timelines too tight.
- **Steal:** after a guess is locked in, someone who thinks it is wrong can put the song on their own timeline. They get the card if the guess was wrong and theirs is right. Everyone starts with 2 steals. Nobody can steal a song from their own playlist, unless everyone has it.
- **Guess the exact year**, **Guess whose song it is** and **Guess the title and artist:** each works on its own, with or without Steal. Only the player whose turn it is guesses, after locking in and before anyone can steal. What a guess is worth depends on Steal:
  - **Steal off: hard mode.** The guess has to be right to keep the card; the right spot alone isn't enough. With several on, all must be right.
  - **Steal on:** each right guess earns one steal, but only if the spot was right too. A wrong one costs nothing.
- Title and artist are one setting and count as one guess: both must be right, and together they earn one steal. They are typed, and forgiving: capitals, accents, punctuation, a leading "the", brackets and version notes don't matter, and longer answers may have more wrong letters (`near()`). Numbers must match. Any one of the listed artists will do. If the game says no but the table disagrees, "Count it" on the result page overrules it, and can be undone.
- Steal and guessing whose song it is need at least 3 players. With two, every song is the other player's. The exact year and the title and artist work with two, as hard mode.
- On several phones, the others get 12 seconds to steal, or until all have said no. Around one phone nothing is timed.
- Order of a turn: `dj`, `place`, `extra` (the guesses), `steal`, `reveal`. Steps that are off are skipped. `judge()` works out the whole result.

The owner chose these rules: steals as the reward when Steal is on, hard mode when it is off, two steals each, and only the current player guesses. The owner wants to be asked about game design choices before they are built.

## Logo

"Side-eye": a dark record with a red face glancing sideways, and one accent, blue light on the grooves. The owner tried a six-colour version and found it too busy, so keep it to dark, red and blue. Lettering is Bowlby One.

- Large on an empty start page, one line once players are added and on the join page. Not on turn screens, and no loading screen.
- `icon.svg` is the simplified small version for browser tabs. `icon-180.png` is the iPhone home screen icon, `icon-512.png` Android's, and `preview-2.png` the picture chats show for the link. Chats remember previews by address, so give a changed picture a new file name.

## Two ways to play

- **One phone:** everyone is added on one phone, which is passed around.
- **Own phones:** one main phone is signed in to Spotify, connected to the speaker and runs the game. Choosing it shows the code right there. Friends scan it, add a name, colour and playlist link, and see their own timeline. They do not sign in. The host can play on the main phone too.

## Stack

- `index.html`: the whole game in plain HTML, CSS and JavaScript. No framework, no build step. The owner has decided to keep it that way for now. If it keeps growing after a real game night, consider moving to Svelte while it is still small.
- `mqtt.min.js`, `qrcode.js`: the only libraries, bundled. Licences are in `THIRD-PARTY.txt`.
- GitHub Pages serves the `main` branch from the root. Every push redeploys.
- No server and no database. State is in `localStorage`: `not-my-song-1` (game), `-spotify` (sign-in), `-guest` (a friend's phone). Keep these keys, or convert old data.

### Spotify

- Sign-in is PKCE from the browser. The Client ID is in `index.html` and is not secret. **Never add the Client Secret.**
- The redirect address registered with Spotify is `https://owadestig.github.io/not-my-song/`, with the final slash.
- The app is on Spotify's Personal tier. Only the host signs in, so its user limit does not matter.
- Playlists come from `GET /playlists/{id}/items`, up to 1000 songs. Private playlists and Spotify's own editorial playlists fail.
- Playlist years come from the album's release date, so remasters and compilations are often too late. While a song plays, `dateSong()` searches for the same title and artist in earlier years and uses the earliest. Locking in waits up to two seconds for the answer. An answer never changes a card already on a timeline or already judged. Found years are remembered in `dated`, and years fixed by hand in `fixed` always win. "Year looks wrong?" on the result screen fixes one and judges the guess again.
- Songs play through the Web API on the host's active Spotify device. The Spotify app falls asleep when unused, before a game or during a break in one. The game checks when Start is tapped, on every play, on reload, and when the host comes back after more than a minute away. If it is asleep, a full page (`V.wake`) offers "Open Spotify", and the game carries on by itself when the host returns.
- If the connection is lost mid-game, the game keeps its place and asks the host to connect again.
- A web page cannot bring itself back to the front after the Spotify app opens. Avoid opening the app.

### Talking between phones

- The main phone holds the only real game state. It publishes a `picture()` of it; friends' phones send taps (`tell()` to `onTap()`).
- Messages go over MQTT through free public relays: `broker.emqx.io`, then `broker.hivemq.com` if the first fails when the room opens. No uptime promise.
- Everything is AES-GCM encrypted. The key comes from the secret in the invite link's `#` part, which the relay never sees.
- Taps carry an increasing id and are resent until acknowledged. They also carry the turn number `n`, so late ones are ignored.
- `picture()` must never include the mystery song before the result.
- The main phone must stay open on the game. The others show "Reconnecting" until it is back.

## Making a change

1. Edit `index.html`. Raise `VERSION` and set `UPDATED` (Jamaica time) in every commit that is pushed.
2. Run the tests.
3. Add a line to the version history below, and correct anything above that changed.
4. Push to `main`, then check that the "pages build and deployment" run succeeded. Browsers can show the old page for about ten minutes.

### Tests

They use Python Playwright, Chrome and a simulated Spotify. Nothing has access to a real account.

```
cd tests && npm install && cd ..
python3 tests/several_phones.py   # main phone, two friends, reloads, a dropout, full game, colours, limit
python3 tests/one_phone.py        # passing one phone around
python3 tests/settings.py         # spread-out years, steal, the two guesses
node tests/spelling.js            # which typed titles and artists count
python3 tests/shared_songs.py     # duplicates, songs everyone has, identical playlists
python3 tests/playback.py         # connecting first, Spotify asleep at the start, mid-game and after a break, reconnecting
python3 tests/years.py            # first release years, slow and late answers, the Paste button
```

Set `CHROME` if Chrome is not at `/usr/bin/google-chrome`. They need port 8123 and 9001 free.

## Not yet confirmed on real phones

- Several real phones through the public relays.
- A full game with six people.

Confirmed by the owner: sign-in and starting a song through Spotify.

## Decided against

- The owner of a song saying something about it before the answer.
- Stopping the music when a turn ends.
- Limiting "Swap song".

## Ideas not started

- **Generated decks (the owner wants this later, after polishing the rest):** songs that don't come from the players' playlists, so the game doesn't get stale. Spotify's search can filter by year, or the game could mix public user-made playlists, one per decade. Spotify's own editorial playlists can't be read.
- From the same brainstorm, not decided: a guilty pleasure round (each player marks an embarrassing song), hot seat, defending your song with a vote, a sabotage card, letting everyone guess whose song it is.

- Our own relay, if the public ones prove unreliable.

## Version history

Versions 1 to 17 are from 30 December 2026, versions 18 and up from 31 December.

- **1 to 3:** first hosted version with playlist links, then the Client ID built in.
- **4:** timeline opens as soon as the record is tapped; cards and gaps are easier to tap.
- **5:** own phones mode with a main phone, invite code and a timeline each.
- **6:** version number on the start page.
- **7:** choice between one phone and own phones.
- **8:** player colours, six-player limit, clear right or wrong screen, songs without IDs play in the background, "In the game" playback setting.
- **9:** these notes, and the tests moved into the repository.
- **10:** clear "No sound?" button to start a song again, a tappable record, and a way back in DJ mode.
- **11:** the chosen spot shows a card in the player's colour saying "Your guess here"; confetti stops when the next turn starts.
- **12:** compact scores that fit six players, and instructions moved to "How to play" on the start and join pages.
- **13:** tapping the record while placing grows it back into the full record page, replacing the buttons under it.
- **14:** songs that everyone has are no longer left out, and versions of the same song are matched more carefully. One prompt in the bottom bar instead of two, and nothing jumps when a spot is picked.
- **15:** the bottom bar is filled with the player's colour, with a pill button that suits rounded iPhone screens.
- **16:** simpler start page: connect Spotify first, code shown with "Own phones", "Start game" in the bottom bar. Removed DJ mode, in-page playback, files, pasted lists and samples.
- **17:** "How to play" moved to the bottom of the start and join pages, since it is rarely opened.
- **18:** a page that wakes a sleeping Spotify, automatic first release years, a more compact timeline, the result shown in place, a Paste button, a smaller picture, a calmer player list with undo, and shorter text after a player's first turn.
- **19:** the bottom bar hides while typing, so it no longer covers the form above the iPhone keyboard.
- **20:** the logo: start page, join page, tab and home screen icons, and link preview. It replaces the small picture of cards.
- **21:** calmer logo: dark record, red face, blue accent.
- **22:** game settings: spread-out years (on), steal, guess the exact year, and guess whose song it is.
- **23:** both guesses work without Steal, as a hard mode where they must be right to keep the card.
- **24:** guess the title and artist, typed and forgiving, with "Count it" for close calls.
