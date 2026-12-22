# Design guide

The look: a plain, trustworthy local-business site. White and very light grey sections, one strong blue, slate gray accents, thin borders and soft shadows. Bold geometric headings sit over quiet grey body copy. Every section leads to a button or a phone number.

Exact values live in `tokens.css`.

## Colour

| Token | Value | Use |
|---|---|---|
| `--primary` | #1d5fa6 | Standard buttons, links, icons, outlines |
| `--accent` | #134a86 | Promo bar, the most important button in a section, sale prices |
| `--ink` | #141b24 | Headings and strong text |
| `--muted` | #5d6d83 | Body copy, captions, small labels |
| `--line` | #e1e7ef | All borders and dividers |
| `--page` | #f9fafb | Tinted sections, card headers |
| `--band` | #f3f4f6 | Quick-start bar, section tags |
| `--slate` | #4a5768 | Account button |
| `--charcoal` | #4a5768 | Second button in a pair |
| `--footer` | #2a3441 | Footer, step circles |
| `--promo-ink`, `--promo-band` | #123a69, #9cc6ea | The hero offer card only |

- The palette is blue, white and gray. Blue marks things to click and prices on sale. Keep it out of body copy.
- Light blue appears only in the offer card, so the offer stands out from everything else.

## Type

Headings use **Montserrat** (700, or 800 in the offer card) with slightly tight letter spacing. Everything else uses **Open Sans**. Both are free from Google Fonts.

| Role | Size / line | Weight |
|---|---|---|
| Hero heading | 36 / 45 (24 / 30 on phones) | 700 |
| Section heading | 30 / 36 | 700 |
| Sub-section heading | 24 / 32 | 700 |
| Card and footer heading | 18 / 28 | 600 to 700 |
| Lead copy | 16 / 24 (18 / 28 in the hero) | 400 |
| Copy, buttons, chips | 14 / 20 | 400 to 700 |
| Small label | 12 / 16, capitals, 0.1em spacing | 700 |

## Layout

- Content is up to 1248px wide with at least 16px at each side.
- Sections have 64px above and below, and alternate between white and `--page`.
- Two-column sections are equal halves with a 48px gap. Feature cards use a 24px gap, product cards 16px.
- Column changes: two-up cards from 640px, desktop hero from 768px, three-up cards and split sections from 1024px.

## Shape and depth

- Corners: 6px for buttons and fields, 8px for small tiles, 12px for cards, 16px for photos and floating cards, fully round for chips.
- Every card has a 1px border and a faint shadow. The shadow grows slightly on hover.
- Large shadows are only for things that float over a photo or map.

## Page order

1. **Promo bar:** one offer, can be closed.
2. **Header:** menu left, logo centred, account right. All links sit in the menu, at every size.
3. **Hero:** photo with a dark blue fade behind the text on the left, clear on the right. An offer card can sit on the right. On phones the photo and offer come first, with the text below on a light background.
4. **Quick-start bar:** two or three choices and a button.
5. **Why choose us:** six cards with an icon, a short title and "Learn more", which opens a sentence.
6. **About:** tag, heading, rating, copy, four facts and two buttons. Photo gallery alongside.
7. **Products and prices:** three cards, each with a picture, name, features, price and two buttons.
8. **How it works:** four numbered steps with a friendly photo of people.
9. **Location:** full-width map with a contact card over it.
10. **Footer:** three columns on dark grey.

## Buttons

| Class | When |
|---|---|
| `btn btn-accent btn-lg` | The main action of the hero or a section |
| `btn` | Standard action |
| `btn btn-dark` | The softer choice next to a blue button |
| `btn btn-outline` | Phone number, or a second action |
| `btn-quiet` | Header controls |

Button text says what happens: "See prices", "Get directions".

## Motion

Cards fade in and rise 20px over 0.5s, 0.1s apart, once, as they scroll into view. Hover changes take 0.15s. Nothing moves for people who ask their device for less motion.

## Images and icons

- Photos: real, daylight, eye-level or aerial shots of the actual place. One warm photo of people.
- Product pictures: a single object at an angle on a plain light background, all from the same viewpoint.
- Icons: Lucide outline icons, 2px line, in blue. 32px in feature cards, 16 to 20px elsewhere.

## Readability

- Text in the blue offer band is dark. White on that light blue is hard to read.
- Prices and buttons line up across product cards of different lengths.
- Keep body text at `--muted` or darker, so it stays readable on tinted sections.
