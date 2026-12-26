"""Everything on the profile that is written by hand. Live numbers come from github_data.py."""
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


PROJECTS = [
    Project("release-lint", "Lints a built iOS or Android app for release mistakes before you upload it.",
            ["cli", "github-action"], "app-release-lint"),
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
