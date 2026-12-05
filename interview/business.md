# Business interview

For users making reels for a business other than Kangen. Ask one question at a time, in their language.

1. What's the business, in one sentence? What do you sell, and roughly at what price?
2. Who buys it? Describe one real customer.
3. What problem does it solve for them, in their words?
4. What proof can you show legally and honestly? (Before/after you're allowed to show, reviews with permission, demos, numbers you can back up.)
5. **What must you never claim?** Industry rules, your regulator (FDA, DTI, SEC, PRC boards…), your company's policies. Health, income, investment-return and "guaranteed" claims are the usual traps. Write every one down.
6. How do you sound? Formal, kwela, warm, expert? Which languages, mostly which?
7. Which platforms do you post on?
8. What should people do after watching: message you a word, tap a link, visit the store?
9. What is your "end shot": the one image that says your business (the product in use, your storefront, a happy result you're allowed to show)?
10. What can you realistically film every week? (Your space, your product, your hands at work, customers with permission…)
11. Any words the voice clone might say wrong? (Brand names, local words.)

12. Do you already write your own scripts, or do you want me to write them from reels you like? (Both work any day; this sets the default.)
Then write `my-studio/profile.md`, read the yaml block back and ask them to confirm before saving.

```yaml
mode: business
name: <on-camera name>
languages: [<main language>, <second>]
cta: "<their exact CTA line>"
respell: {}
end_tags: [end-shot]
script_source: write   # or: own (they bring finished scripts)
banned: [<every claim from question 5>]
```

Below the yaml block, write short sections: **Business**, **Customer**, **Proof we can show**, **Never claim** (with the reason), **Tone notes**, **What they can film**.
Then give them a starter shot list of 15 shots built from question 10, saved as `my-studio/broll-inbox/SHOT-LIST.md`.
