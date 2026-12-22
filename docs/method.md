# Matching method

## Comparing two neighborhoods

Let *p* and *q* be the share of places of each type in two neighborhoods. Their similarity is the Bhattacharyya coefficient:

    similarity = sum over types of sqrt(p * q)

It is 1 when the two mixes are identical and 0 when they have no types in common. The square root keeps a few very common types, such as doctors' offices, from drowning out the rest.

When the user picks activities, those types are multiplied by 3 and each neighborhood is rescaled to unit length before comparing. The factor of 3 is a judgment call.

The course team tried extra weight on preferences and dropped it, because it made the tool too much like searching for "best restaurants" in the target city. Here the weight is optional and mild. Across every Chicago neighborhood and every single activity, picking one keeps 85% of the original top-three matches on average, so the neighborhood itself still drives the result.

All 197 place types found in both cities are used, including everyday ones like banks and dentists. They help describe whether an area is residential, commercial or industrial. Only 43 leisure and shopping types are offered as choices in the app. Types with fewer than five places in either city are left out, because they can't guide a match. "Tourist Attractions" is one of them: the D.C. data has almost none.

## Evaluation

There is no answer key for "which D.C. neighborhood is most like Wicker Park", so `backend/evaluate.py` measures two things that a good method should get right.

**Does it recommend the same place to everyone?** For each Chicago neighborhood, take the top three D.C. matches. Then find the D.C. neighborhood that appears most often.

**Can it recognize a neighborhood from half its places?** Assign each place at random to one of two halves. For each neighborhood's first half, find the most similar second half in the same city. A method that captures something real should often find its own other half. The result is averaged over 200 random splits.

The baseline is the course version's method: min-max scale the raw counts, then use Euclidean distance. It runs here on the same place counts as the new method. The course app ran it on taxi-weighted counts, so these figures compare the two methods and don't score the original app.

The split-half test shows that the profiles are distinctive. It doesn't show that people would agree with the matches.

## Checking the data pipeline

The counts in `data/` are the ones the team produced in 2023. Running the rewritten pipeline on the team's saved search results reproduces them almost exactly. The total differs by 10 places out of 32,751 in Chicago, and by 1 out of 11,720 in D.C. The rewrite removes duplicates by place ID, while the original only removed rows that were identical in every column.
