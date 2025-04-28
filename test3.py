import random
# Group combinations by their average CPU count

tiers = {
    'low': [[2,2,2,3], [2,2,3,3], [2,3,3,3]],
    'medium': [[3,3,3,4], [3,3,4,4], [3,3,4,4], [3,4,4,4]],
    'high': [[4,4,4,5], [4,4,5,5], [4,5,5,5],
             [5,5,5,6], [5,5,6,6], [5,6,6,6],
             [6,6,6,7], [6,6,7,7], [6,7,7,7],
             [7,7,7,8], [7,7,8,8], [7,8,8,8]]
}

# Sampling probabilities for each tier
tier_probs = {'low': 0.5, 'medium': 0.3, 'high': 0.2}

def tiered_sample_combinations(n_samples):
    samples = []
    for _ in range(n_samples):
        # First select tier
        tier = random.choices(list(tier_probs.keys()), 
                             weights=list(tier_probs.values()))[0]
        # Then random combination from tier
        samples.append(random.choice(tiers[tier]))
    return samples


samples = tiered_sample_combinations(100)
print()