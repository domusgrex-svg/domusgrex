---
title: "Cybersecurity Basics for Small Businesses: The Controls That Matter"
description: Which cyber security steps matter most for a small Canadian business? A practical, prioritized checklist with a worked example, based on Cyber Centre guidance.
date: 2026-12-28
tags: Security, Compliance, Small business
keyword: small business cybersecurity canada
---

If you run a small business, you probably do not have an IT department. You may have a shared laptop, a cloud email account, a bookkeeping app, a few phones and a website someone built years ago. That is exactly the setup attackers like: plenty of valuable data, few defences, and nobody watching.

The good news is that you do not need an enterprise budget to get much safer. The Canadian Centre for Cyber Security (the Cyber Centre, part of the Communications Security Establishment) publishes guidance written for organizations your size. This article turns that guidance into a short, ordered checklist you can work through in a few weeks. It is general information, not a security audit of your business.

## What the Cyber Centre says about small organizations

The Cyber Centre's [baseline cyber security controls for small and medium organizations](https://www.cyber.gc.ca/en/guidance/baseline-cyber-security-controls-small-and-medium-organizations) are a condensed, lower-cost, lower-burden set of controls meant to get the most out of a limited security effort. The guidance is aimed at organizations with fewer than 500 employees, and it organizes its recommendations into 13 control categories. It was designed with cybercrime in mind, which the Cyber Centre's National Cyber Threat Assessment 2018 judged to be the cyber threat most likely to affect Canadian small and medium organizations. The baseline controls also underpin the CyberSecure Canada certification program.

Two points are worth taking from that:

- **The guidance is realistic about budgets.** It is built on the idea that a short list of well-chosen controls beats a long list nobody follows.
- **The threat is mostly ordinary crime.** Phishing emails, stolen passwords, unpatched software and ransomware are far more common than movie-style attacks. Ordinary controls stop ordinary crime.

For the full list of the 13 categories and the exact wording, read the Cyber Centre's guide itself. The checklist below is our own plain-language grouping of widely recommended practices, and it does not replace that document. The Cyber Centre also publishes a shorter page on [cyber security for small business](https://cyber.gc.ca/en/guidance/cyber-security-small-business) and a document on [top measures to enhance cyber security for small and medium organizations](https://cyber.gc.ca/en/guidance/top-measures-enhance-cyber-security-small-and-medium-organizations-itsap10035).

## Start by knowing what you have

You cannot protect what you have not listed. Before changing any settings, spend an hour writing down:

- **Devices:** every computer, phone, tablet and router, including personal devices staff use for work.
- **Accounts:** email, accounting, payroll, website admin, domain registrar, social media, cloud storage. Note who has access to each.
- **Data:** where customer names, contact details, payment information and employee records live.
- **Suppliers:** which outside companies hold your data or have access to your systems (IT helper, web developer, software vendors).

This inventory also supports your privacy duties. If you hold personal information, our guide to [PIPEDA basics for small businesses](/blog/pipeda-privacy-small-business) explains what you are accountable for, and [how to write a privacy policy for your website](/blog/privacy-policy-small-business-website) covers what you tell customers about it.

## The controls that matter most, in priority order

Work through these roughly in order. Each one blocks a common way small businesses get hurt.

| Priority | Control | What it looks like in practice | Common threat it blocks |
|---|---|---|---|
| 1 | Strong sign-in with multi-factor authentication (MFA) | Turn on MFA for email, banking, accounting, cloud storage and admin accounts. Use a password manager so every account has a unique, long password. | Stolen or reused passwords |
| 2 | Keep software updated | Turn on automatic updates for operating systems, browsers, apps, routers and your website platform. Retire devices that no longer receive updates. | Attacks on known, already-fixed flaws |
| 3 | Back up and test restores | Keep copies of important data that are separate from your main systems, and try restoring a file every few months. | Ransomware, hardware failure, accidental deletion |
| 4 | Security software and safe configuration | Use up-to-date protection on every computer, keep built-in firewalls on, and remove software nobody uses. | Malware, risky downloads |
| 5 | Limit access | Give each person their own account. Staff get only the access their job needs. Remove access the day someone leaves. | Insider mistakes, former employees, shared-password sprawl |
| 6 | Train and remind your people | Short, regular sessions on spotting phishing, fake invoices and urgent "change the bank details" requests. | Phishing and payment fraud |
| 7 | Secure your website, email and cloud services | Keep your site platform and plugins current, use MFA on hosting and domain accounts, and review who can send mail as your domain. | Defacement, account takeover, spoofed email |
| 8 | Write a simple incident playbook | One page: who to call, what to disconnect, who to notify, where backups are, and who speaks to customers. | Panic and delay when something goes wrong |

You will notice that none of these requires buying specialist equipment. Most are settings, habits and a few hours of setup.

### Why MFA and updates come first

Compromised credentials and unpatched software are two of the most common ways in. MFA means a stolen password alone is not enough to get into an account, and updates close holes that are publicly known. Doing just these two things across your email, financial and admin accounts gives you a large improvement for a modest amount of effort.

### Why backups deserve a restore test

A backup you have never restored is a hope, not a control. Backups that sit permanently connected to your main computer can be encrypted by ransomware along with everything else, so keep at least one copy that is separate or offline. Then actually restore a sample file to confirm the process works and you know how long it takes.

## A worked example: a five-person plumbing business

Imagine a plumbing company with five staff. The owner handles bookkeeping on a laptop, the office manager schedules jobs and sends quotes by email, and three plumbers use their own phones to take photos and message customers. Customer names, addresses and phone numbers live in email, a spreadsheet and a cloud accounting app.

Here is how a month of effort could look:

**Week 1: inventory and accounts.** The owner lists all devices, accounts and who uses them. They find a former apprentice who still has access to the shared scheduling spreadsheet, and an old website admin login nobody remembers creating. Both are removed.

**Week 2: sign-in.** The owner and office manager set up a password manager and turn on MFA for email, the accounting app, the bank and the domain registrar. The plumbers turn on screen locks and MFA for their email on their phones.

**Week 3: updates and backups.** Automatic updates are switched on for the laptops, phones and the office router. The spreadsheet and accounting exports are backed up to a separate location, and the office manager restores one file to prove it works.

**Week 4: people and playbook.** A 20-minute team talk covers one real-looking fake invoice and one "urgent" bank-detail change request. The team agrees a rule: any change to payment details is confirmed by phone, using a number already on file. The owner writes a one-page playbook listing who to call if an account is compromised.

Total outlay: a few hours per week for one month, mostly spent changing settings. The business now has a much harder target and a clear response if something happens.

## What to do if something goes wrong

Even good controls do not remove all risk, so decide in advance what happens next. Your one-page playbook should cover:

1. **Contain it.** Disconnect the affected device from the network and change passwords for affected accounts from a clean device.
2. **Preserve evidence.** Keep suspicious emails and note times. Do not wipe devices until you know what happened.
3. **Recover.** Restore from your tested backup.
4. **Report where required.** If personal information was lost or accessed and there is a real risk of significant harm, PIPEDA expects you to report the breach and notify the people affected, and to keep records of breaches. See our [PIPEDA overview](/blog/pipeda-privacy-small-business) and the Office of the Privacy Commissioner of Canada at [priv.gc.ca](https://www.priv.gc.ca) for current requirements.
5. **Tell your insurer and your bank** if money or payment details are involved, and consider reporting fraud to the police and the Canadian Anti-Fraud Centre.
6. **Learn from it.** Update your checklist and tell staff what changed.

## A monthly security checklist

Once the basics are in place, a short recurring routine keeps them in place:

- [ ] Confirm automatic updates are still on and no device is out of support.
- [ ] Review who has access to each important account; remove leavers.
- [ ] Restore one file from backup.
- [ ] Share one short phishing or fraud reminder with staff.
- [ ] Check that MFA is enabled on any new accounts or tools added this month.
- [ ] Ask your suppliers how they protect your data when you onboard a new one.

## Where software can help

Good habits matter more than any tool, but organized records help. Keeping a clear list of staff, access and responsibilities is easier when your customer and workforce information is not scattered across spreadsheets. Our platforms, including DomIQ for customer records and OpsDomo for workforce management, are in development, and you can read what we have published about them on the [platforms page](/platforms). Nothing in them replaces the controls above.

## The short version

- Know your devices, accounts, data and suppliers.
- Turn on MFA and use a password manager.
- Keep everything updated automatically.
- Back up, and test the restore.
- Give each person their own account and only the access they need.
- Train people to spot phishing and payment fraud.
- Write a one-page incident playbook before you need it.

Read the Cyber Centre's [baseline controls guide](https://www.cyber.gc.ca/en/guidance/baseline-cyber-security-controls-small-and-medium-organizations) for the official, complete list, and check whether certification such as CyberSecure Canada is relevant to your customers or contracts. If your business handles sensitive data, or you are unsure where to begin, consider consulting a qualified IT security professional.
