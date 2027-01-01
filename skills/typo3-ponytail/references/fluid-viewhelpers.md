# Built-in Fluid ViewHelpers cheat sheet

Check this reference on rung 4 of the Decision Ladder before creating a custom Fluid ViewHelper in TYPO3 v13 or v14.

## Strings, arrays, and template logic

| Instead of a custom ViewHelper for... | Use built-in ViewHelper... |
| --- | --- |
| `explode()` in templates | `<f:split value="{list}" separator="," />` |
| `implode()` in templates | `<f:join value="{items}" separator=", " />` |
| `str_replace()` in templates | `<f:replace value="{text}" search="a" replace="b" />` |
| `array_slice()` or `mb_substr()` | `<f:slice value="{items}" offset="0" length="3" />` |
| First or last item in an iterable | `<f:first haystack="{items}" />`, `<f:last haystack="{items}" />` |
| Counting items | `<f:count subject="{items}" />` |
| Grouping rows by property | `<f:groupedFor each="{items}" as="group" groupBy="category">` |
| Prefix, suffix, or substring/member checks | `<f:startsWith>`, `<f:endsWith>`, `<f:contains>` |
| Reading PHP constants or enum cases | `<f:constant name="\Vendor\Ext\MyEnum::Case" />` |
| Local template variables or aliases | `<f:variable name="x" value="..." />`, `<f:alias map="{...}">` |
| Trimming whitespace between tags | `<f:spaceless>` |
| Multi-branch equality checks | `<f:switch expression="{val}"><f:case value="a">...</f:case></f:switch>` |

## Formatting

| Instead of a custom ViewHelper for... | Use built-in ViewHelper... |
| --- | --- |
| Dates and times | `<f:format.date format="Y-m-d">{item.date}</f:format.date>` |
| Truncating text | `<f:format.crop maxCharacters="120" respectWordBoundaries="true">{text}</f:format.crop>` |
| Numbers, currencies, and file sizes | `<f:format.number>`, `<f:format.currency>`, `<f:format.bytes>` |
| Case changes (`lower`, `upper`, `capital`) | `<f:format.case mode="lower">{text}</f:format.case>` |
| JSON encoding for attributes/data | `<f:format.json value="{data}" />` |
| Line breaks, padding, `sprintf` formatting | `<f:format.nl2br>`, `<f:format.padding>`, `<f:format.printf>` |
| Removing tags or rendering RTE content | `<f:format.stripTags>`, `<f:format.html>` |
| Explicit HTML escaping | `<f:format.htmlspecialchars>` |

> [!WARNING]
> Never use `<f:format.raw>` on untrusted input to bypass escaping. Use `<f:sanitize.html>` or `<f:format.html>` instead.

## HTML transformation and security

| Need | Use built-in ViewHelper... |
| --- | --- |
| Safely render untrusted HTML (via `typo3/html-sanitizer`) | `<f:sanitize.html>{html}</f:sanitize.html>` |
| Resolve `t3://` links without full `lib.parseFunc` | `<f:transform.html selector="a.href">{html}</f:transform.html>` |
| Check frontend authentication or user group | `<f:security.ifAuthenticated>`, `<f:security.ifHasRole role="...">` |
| CSP nonce for unavoidable inline `<script>` / `<style>` | `<f:security.nonce directive="script-src" />` |

## Assets and page metadata

| Need | Use built-in ViewHelper... | TYPO3 version |
| --- | --- | --- |
| Register CSS, JS, or ES modules via `AssetCollector` | `<f:asset.css>`, `<f:asset.script>`, `<f:asset.module>` | v13 and v14 |
| Set page `<title>` from Fluid | `<f:page.title>` | **v14+ only** (on v13, use `PageTitleProvider`) |
| Set meta/OpenGraph tags from Fluid | `<f:page.meta>` | **v14+ only** (on v13, use `MetaTagManagerRegistry`) |
| Inject raw head/footer markup from Fluid | `<f:page.headerData>`, `<f:page.footerData>` | **v14+ only** (on v13, use `AssetCollector` / `PageRenderer`) |

## Links, URIs, media, content, and localization

| Need | Use built-in ViewHelper... |
| --- | --- |
| Link or URI to pages, actions, files, email, or TypoLink | `<f:link.typolink>`, `<f:link.page>`, `<f:link.action>`, `<f:link.file>`, `<f:link.email>`, and matching `<f:uri.*>` |
| Image processing (crop, WebP/AVIF, dimensions) | `<f:image>` / `<f:uri.image>` |
| Audio, video, or FAL media rendering | `<f:media>` |
| Render a single Record object or ContentArea column | `<f:render.record record="{record}" />`, `<f:render.contentArea contentArea="{content.main}" />` |
| Render a TypoScript object when needed | `<f:cObject typoscriptObjectPath="lib.example" />` |
| Translate XLF labels with arguments | `<f:translate key="label.key" arguments="{0: name}" />` |

## Icons and backend modules

Add the core namespace for `core:*` ViewHelpers:

```html
xmlns:core="http://typo3.org/ns/TYPO3/CMS/Core/ViewHelpers"
```

| Need | Use built-in ViewHelper... |
| --- | --- |
| Registered system/custom icons | `<core:icon identifier="actions-page-open" size="small" />` |
| Record-type icon with overlays | `<core:iconForRecord table="pages" row="{page}" size="small" />` |
| Backend info/warning/error box | `<f:be.infobox title="..." state="{f:constant(name: 'TYPO3\\CMS\\Core\\Type\\ContextualFeedbackSeverity::INFO')}">` |
| Backend module links, URIs, action menus, assets | `<f:be.link>`, `<f:be.uri>`, `<f:be.menus.actionMenu>`, `<f:be.pageRenderer>` |

## When a custom ViewHelper IS justified

Only create a custom ViewHelper when **all three** hold:

1. No built-in `f:*`, `core:*`, or `be:*` ViewHelper, Fluid partial, or Core DataProcessor solves it cleanly.
2. The same presentation logic is reused across multiple templates (not a one-off snippet).
3. It performs pure presentation formatting rather than database queries, HTTP calls, or business rules.
