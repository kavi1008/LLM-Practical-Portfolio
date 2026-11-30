# Lab 2 — AI in Everyday Challenges

## Objective

Our group worked on **The Food Waster** challenge. We designed FoodLoop for students who buy more food than they use, forget what they have at home, or are looking for affordable food.

## Group activity

We made a mobile-style browser prototype where students can track groceries, get reminders, find recipe ideas, and try listing surplus food. We also prepared a short presentation about the problem, the app, and where AI could fit into it.

- [Group members](group-activity/group-members.md)
- [Activity outcomes](group-activity/activity-outcomes.md)
- [Discussion summary](group-activity/discussion-summary.md)
- [FoodLoop project files](group-activity/FoodLoop_App/)
- [Group presentation](group-activity/FoodLoop_App/FoodLoop_presentation_2-4_min.pptx)

## How to run FoodLoop

1. Download [index.html](group-activity/FoodLoop_App/index.html) and open it in Chrome or another modern browser.
2. Select **Food** in the bottom navigation. Click **+**, enter **Tomatoes** with a quantity of **6**, and set tomorrow as the best-before date. Save the item to see its reminder.
3. On the tomato card, use **Used** to record **4** and **Waste** to record **2**.
4. Open **Insights** to see the suggested quantity for the next shop and export the food log if needed.

## Results and evidence

In Chrome, the demo showed the reminder, saved the two tomato entries in the CSV, and suggested **4–5 tomatoes** for the next shop. The saved log was still there after reloading. The built-in recipe view and local surplus listing also worked.

<img src="screenshots/foodloop-home.png" alt="FoodLoop dashboard with sample inventory and reminders" width="290"> <img src="screenshots/foodloop-inventory.png" alt="Inventory with six tomatoes, a best-before reminder, and buttons to log use or waste" width="290">

[Home screenshot](screenshots/foodloop-home.png) · [Inventory screenshot](screenshots/foodloop-inventory.png)

## Observations and learning

The shopping suggestion is a rule based on completed purchase logs. The chart bars on the Insights screen use sample values. The original photo form failed when saving an attached image in Chrome, so I used manual entry for the demo.

I learned that the shopping feature only becomes useful once the app has a record of what was bought and what was actually used. The slides propose using an LLM to suggest meals from available ingredients. In the prototype, I can already see how important it is to give that future feature an accurate inventory.
