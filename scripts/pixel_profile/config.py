"""Everything on the profile that is written by hand. Live numbers come from github_data.py.

After changing projects or merged work run: PYTHONPATH=scripts python3 -m pixel_profile.readme
"""
from typing import NamedTuple

USER = "harpreetkbadhan"
NAME = "HARPREET"
TAGLINE = "Harpreet Kumar, senior React Native & full-stack dev"
INTRO = ["8 apps on the App Store & Google Play, 30k+ MAU", "Founder of budgetSum · open-source contributor"]
LOCATION = "Berlin, Germany"


class Link(NamedTuple):
    key: str
    label: str
    icon: str


LINKS = [Link("portfolio", "Portfolio", "globe"), Link("linkedin", "LinkedIn", "linkedin"),
         Link("email", "Email", "mail"), Link("budgetsum", "budgetSum", "receipt")]

# Rows of the log card that do not change with GitHub activity: (ref, message, date)
MILESTONES = [
    ("launch", "budgetSum live on the App Store, built and run alone", "founder"),
    ("release", "8 apps shipped to the App Store & Google Play", "30k+ MAU"),
    ("init", "first day on GitHub", "since 2016"),
]

# Merged through a maintainer's combined pull request, so GitHub search does not list them under my name.
# ECC #4318 carries my commits from #4163 and #4169.
EXTRA_MERGED = [("affaan-m/ECC", 4318)]


class Upstream(NamedTuple):
    repo: str
    name: str
    fixes: list  # (pull request number, what it fixed); `code` is shown brighter

    @property
    def key(self):
        return self.repo.split("/")[1]


UPSTREAM = [
    Upstream("expo/eas-cli", "EAS CLI", [
        (4983, "no more crash when `CI` is set to anything other than `true`, `false`, `1` or `0`"),
    ]),
    Upstream("react/react-native", "React Native", [
        (60323, "iOS: no more NaN sent to CoreGraphics for an outset `boxShadow` with a negative spread on small views"),
    ]),
    Upstream("affaan-m/ECC", "ECC", [
        (4318, "Codex now launches on Windows from npm and pnpm installs, in the order `cmd.exe` would use, without passing prompts through a shell"),
    ]),
    Upstream("invertase/react-native-firebase", "React Native Firebase", [
        (9529, "turning Crashlytics collection on or off now reaches the native SDK immediately"),
        (9524, "storage, messaging and app-check types now resolve from their `types/*` paths"),
    ]),
    Upstream("taskforcesh/bullmq", "BullMQ", [
        (5271, "document that `attemptsMade` counts completed attempts too, and how that differs from Bull"),
    ]),
    Upstream("react-native-netinfo/react-native-netinfo", "NetInfo", [
        (825, "Android apps no longer require Wi-Fi hardware, so Play doesn't hide them from devices without it"),
    ]),
    Upstream("payloadcms/payload", "Payload", [
        (19963, "a failed `COMMIT` in the Drizzle adapters now rejects instead of reporting success"),
    ]),
    Upstream("thedotmack/claude-mem", "claude-mem", [
        (6516, "a setting that turns off the paid condense call for oversized tool output"),
        (6518, "document what the observer output cap does on each provider"),
        (6520, "keep Claude Code's own error notices out of condensed text and wrap-ups"),
        (6624, "give observer sessions a fixed title so each condense call skips a second ~12k-token title request"),
    ]),
    Upstream("expo/expo", "expo/expo", [
        (54163, "`/_expo/debugger` no longer stops the dev server behind a packager hostname"),
    ]),
    Upstream("mjmirza/app-store-compliance", "app-store-compliance", [
        (2375, "skip JS and TS test files"),
        (2376, "recognise React Native and Expo Sign in with Apple"),
        (2398, "name the string that fired, skip CI and e2e text"),
        (2421, "ignore hosts quoted in code comments"),
        (2423, "catch staging hosts in single-quoted and template-literal JS strings"),
    ]),
    Upstream("Nano-Collective/nanocoder", "nanocoder", [
        (2364, "placeholder API key only for local providers"),
        (2367, "price models by exact id only"),
        (2442, "keep session cost totals when a call has no price"),
    ]),
]

STACK = [
    ("Mobile", ["React Native", "Expo", "TypeScript", "Swift", "Kotlin", "Hermes + New Arch", "Reanimated"]),
    ("Web", ["React", "Next.js", "Tailwind CSS", "TanStack Query", "Zustand", "Turborepo"]),
    ("Backend & data", ["Node.js", "NestJS", "MongoDB", "Supabase (Postgres)", "GraphQL", "WebSockets"]),
    ("Cloud & releases", ["AWS (Amplify, ECS, EC2)", "Vercel", "GitHub Actions", "Fastlane", "EAS", "Sentry"]),
    ("Testing", ["Jest", "Testing Library", "Detox", "Maestro", "Swift Testing"]),
    ("AI tooling", ["Claude Code", "MCP", "Cursor", "GitHub Copilot", "OpenAI + Anthropic APIs"]),
]


class Project(NamedTuple):
    repo: str
    about: str
    tags: list
    npm: str = ""
    url: str = ""  # only when it is not one of my GitHub repositories
    language: str = ""


PROJECTS = [
    Project("release-lint", "Finds release mistakes in a built iOS or Android app. CLI, GitHub Action, agent skill.",
            ["ios", "android"], "app-release-lint"),
    Project("react-let-it-snow", "Christmas snow for React and Next.js that piles up on your UI and melts.",
            ["react", "canvas"], "react-let-it-snow"),
    Project("revenuecat-webhooks", "Typed, verified RevenueCat webhooks for Node.js, with a NestJS guard.",
            ["nestjs"], "revenuecat-webhooks"),
    Project("refresh-token-rotation", "Refresh-token rotation with reuse detection (RFC 9700) for Node.js.",
            ["oauth"], "refresh-token-rotation"),
    Project("exercise-moose", "Native macOS menu-bar app for desk exercises while Claude Code works.",
            ["appkit", "swiftui", "macos"]),
    Project("PremiereNight", "Movie discovery app on the TMDb API with an offline watchlist.",
            ["react-native", "zustand"]),
    Project("harpreet-calender", "React date picker with single and range selection and TypeScript types.",
            ["react"], "harpreet-calender", "https://www.npmjs.com/package/harpreet-calender", "TypeScript"),
    Project("wpforms-node-webhook", "Receives WPForms submissions and stores them in MongoDB behind a REST API.",
            ["express", "mongodb"]),
]


class More(NamedTuple):
    key: str
    project: str
    label: str  # {prs} and {people} are filled with live numbers
    icon: str
    url: str
    alt: str = ""  # for labels with live numbers, which would go stale in the README


# Merged pull requests from other people in this repository are counted for the contributors card.
COMMUNITY_REPO = f"{USER}/release-lint"
MORE = [
    More("action", "release-lint", "GitHub Action", "play", "https://github.com/marketplace/actions/release-lint"),
    More("contributors", "release-lint", "{prs} PRs from {people} people", "people",
         f"https://github.com/{COMMUNITY_REPO}/pulls?q=is%3Apr+is%3Amerged+-author%3A{USER}", "merged pull requests from other people"),
    More("moose", "exercise-moose", "Website", "globe", "https://harpreetkbadhan.github.io/exercise-moose/"),
]

BUDGETSUM_PITCH = "Never miss a bill again. An app I build and run alone."
BUDGETSUM = [
    ("product", ["Reminders before every bill is due", "Loans & instalments to the last rate", "What's left after all bills",
                 "Invite your partner for free", "No bank login · GDPR, hosted in the EU"]),
    ("engineering", ["React Native + TypeScript client", "NestJS + MongoDB API", "RevenueCat + StoreKit entitlements",
                     "Idempotent webhooks · push", "6 subscription tiers · 8 languages"]),
]

CLIENTS = [
    ("Wundservice", "Wound-care app for clinicians and patients: offline bedside records, encrypted data.",
     "React Native · Swift Vision · Kotlin ML Kit"),
    ("GAC Winterdienst", "Field-operations app for winter-service crews: routes, geo-tagged tasks, offline sync.",
     "React Native · Maps · Offline-first"),
    ("Flotix", "B2B fleet-expense platform with on-device receipt scanning instead of manual entry.",
     "React Native · Supabase · ML Kit · Apollo"),
    ("Moverly.io", "CRM for moving companies: web dashboard and mobile app on one typed API client.",
     "Next.js · React Native · Turborepo"),
    ("Barber X", "Booking platform with mobile and desktop in real-time sync and reconnection.",
     "React Native · Electron · WebSockets"),
    ("Private repositories", "Client products built at List & Sell GmbH, Berlin. Architecture details on request.",
     "Code stays private"),
]

AGENT_STEPS = [
    ("plan", "scope, constraints & acceptance criteria, written first"),
    ("build", "small, reviewable diffs · tests run on every step"),
    ("review", "I read every diff · check it on a real device · then a PR"),
    ("context", "rules, skills & hooks live in git, reviewed like code"),
    ("tools", "MCP → Figma · Sentry · GitHub · Linear · browser automation"),
    ("guard", "allowlists + pre-tool hooks: no destructive commands or secrets"),
    ("product", "read-only in-app assistant: a person completes the action"),
]
