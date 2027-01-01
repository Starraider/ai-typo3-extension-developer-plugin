# TYPO3 Core built-ins and bundled frameworks

Consult this reference on rungs 3 and 5 of the Decision Ladder before introducing new PHP classes, architecture layers, or Composer dependencies in TYPO3 v13 and v14 extensions.

## Architecture and configuration shortcuts

| Instead of building... | Use TYPO3 v13/v14 built-in... | Notes / version |
| --- | --- | --- |
| Full Extbase Model/Repository/Controller stack for read-only output | TCA + `FLUIDTEMPLATE` / `PAGEVIEW` + Core DataProcessors, or installed `friendsoftypo3/content-blocks` | Core DataProcessors include `database-query`, `files`, `record-transformation`, `menu`, `flex-form`, `page-content`, `gallery`, `split`, `site`, `site-language`, and `comma-separated-value`. Reserve Extbase for forms, writes, complex domain logic, or rich plugin workflows. |
| Full column definitions in `ext_tables.sql` | TCA `columns` and `ctrl` auto-generation | TYPO3 v13+ auto-creates database columns from TCA. Keep `ext_tables.sql` only for custom indexes, keys, or non-TCA columns. |
| Custom backend CRUD module | Standard TCA + Web > List module + FormEngine validation | Add a backend module only when editors genuinely need workflows that Web > List, filters, and record actions cannot provide. |
| Bespoke `AbstractTask` Scheduler class | Symfony Console Command (`#[AsCommand]`) run via Scheduler's "Execute console commands" task | Prefer CLI commands when arguments/options suffice. Use the `typo3-scheduler-task` skill only when a custom TCA-backed task record is truly needed. |
| Manual `sys_template` static includes or sprawling `ext_conf_template.txt` | Site Sets (`Configuration/Sets/<set>/config.yaml`, `settings.definitions.yaml`, `setup.typoscript`, `page.tsconfig`) | TYPO3 v13+ native dependency ordering and typed site settings. |
| Repetitive YAML service tags and legacy `$GLOBALS['TYPO3_CONF_VARS']['SC_OPTIONS']` hooks | PHP Attributes (`#[AsEventListener]`, `#[AsController]`, `#[AsCommand]`, `#[AsAllowedCallable]`, `#[Autowire]`, `#[Autoconfigure]`) + default `Services.yaml` autowiring | Keep YAML only for overrides that attributes cannot express (such as Extbase frontend controllers needing `public: true`). |

## Core APIs replacing custom utilities

| Instead of building... | Use TYPO3 v13/v14 Core API... | Notes / version |
| --- | --- | --- |
| Raw cURL wrappers or extra HTTP client packages | `TYPO3\CMS\Core\Http\RequestFactory` | Honors TYPO3 proxy, timeout, and TLS settings. |
| Custom HTML email builders or PHPMailer | `TYPO3\CMS\Core\Mail\FluidEmail` + `MailerInterface` | Uses TYPO3 mail transport config and Fluid templates. |
| Hand-rolled offset/page-link math | `QueryResultPaginator` / `ArrayPaginator` + `SimplePagination` or `SlidingWindowPagination` | Built into `TYPO3\CMS\Core\Pagination\*` and Extbase pagination. |
| Standalone template instantiation (`StandaloneView`) | `TYPO3\CMS\Core\View\ViewFactoryInterface` | Standard since v13.3+ and v14; replaces deprecated `StandaloneView`. |
| Manual `headerData` strings or custom asset loaders | `AssetCollector` (or `<f:asset.*>` in Fluid) | Deduplicates assets and cooperates with TYPO3 CSP handling. |
| Hardcoded ISO country arrays | `TYPO3\CMS\Core\Country\CountryProvider` + TCA `type => 'country'` | Localized names and official ISO metadata included. |
| Custom SVG file readers | `TYPO3\CMS\Core\Imaging\IconFactory` (or `<core:icon>`) | Uses IconRegistry caching and consistent sizing/overlays. |
| Custom HMAC signing or nonce helpers | `TYPO3\CMS\Core\Crypto\HashService` | Built-in timing-safe HMAC validation and secret derivation. |
| Custom HTML stripping or regex sanitizers | `TYPO3\CMS\Core\Html\SanitizerBuilderFactory` (`typo3/html-sanitizer`) | Battle-tested XSS protection; never use regex to sanitize HTML. |
| Custom login/form throttling tables | `TYPO3\CMS\Core\RateLimiting\RateLimiterFactory` | Wraps `symfony/rate-limiter` using TYPO3's request context. |
| Manual session/user/language globals | `TYPO3\CMS\Core\Context\Context` aspects | Read `frontend.user`, `language`, `visibility`, and `date` cleanly. |
| Custom PSR-15 URL rewriters or `.htaccess` hacks | `UriBuilder`, `SiteFinder` / `Site::getRouter()`, `LinkFactory`, and YAML Route Enhancers | Built-in mappers: `PersistedAliasMapper`, `SimpleEnhancer`, `PluginEnhancer`, `PageTypeDecorator`. |
| Raw `mysqli`/PDO queries | `ConnectionPool` / `QueryBuilder` (Doctrine DBAL) | Provides parameterized bindings and automatic restriction containers. |
| Custom file/array caching | `CacheManager` or `#[Autowire(service: 'cache.<name>')]` | Honors TYPO3 cache backends, tags, and flushing. |
| Custom `error_log` or log file writers | PSR-3 `LoggerInterface` / `LoggerAwareInterface` | Configurable via TYPO3 `LOG` configuration. |

## Already-bundled Composer packages to check first

Before proposing `composer require`, inspect the project's `composer.json` and `composer.lock` for packages already available through TYPO3 Core or installed extensions:

- **Symfony components:** `symfony/string`, `symfony/uid`, `symfony/mime`, `symfony/console`, `symfony/rate-limiter`, `symfony/messenger` (when installed)
- **Database & PSR standards:** `doctrine/dbal`, `psr/http-client`, `psr/http-message`, `psr/log`
- **Common TYPO3 extensions:** `typo3/cms-form`, `friendsoftypo3/content-blocks`, `georgringer/news`, or project-specific sitepackage helpers

Do not assume an optional package is installed; verify it in `composer.json` / `composer.lock` first.
