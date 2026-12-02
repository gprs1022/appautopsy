"""Produce reproducible product research signals from scoped, cited inputs."""
import collections
import datetime
import re


def listing_keywords(fields):
    stop = set('a an and the for from in is it of on or to with your'.split())
    counts = collections.Counter()
    refs = collections.defaultdict(list)
    for key in ('name', 'description'):
        value = fields.get(key) or ''
        for word in re.findall(r'[^\W\d_]{2,}', value.casefold()):
            if word not in stop:
                counts[word] += 1
                if key not in refs[word]:
                    refs[word].append(key)
    return [{'term': term, 'mentions': count, 'fields': refs[term]} for term, count in counts.most_common(25)]


def release_history(items):
    groups = collections.defaultdict(set)
    for item in items:
        day = datetime.date.fromisoformat(item['date'])
        groups[(item['target'], item['storefront'])].add((day, item['source_ref']))
    output = []
    for (target, storefront), records in sorted(groups.items()):
        dates = sorted({day for day, _ in records})
        gaps = [(b - a).days for a, b in zip(dates, dates[1:])]
        output.append({'target': target, 'storefront': storefront, 'latest_observed': dates[-1].isoformat(),
                       'days_between_observed_releases': gaps, 'abandonment': 'unknown',
                       'source_refs': sorted({ref for _, ref in records})})
    return output


def sdk_cost(items):
    output = []
    for item in items:
        record = {'sdk': item['sdk'], 'source_ref': item['source_ref'], 'actual_spend': None}
        keys = ('unit_price', 'units', 'price_source_ref', 'price_date', 'currency', 'period', 'unit')
        if all(item.get(key) is not None for key in keys):
            if item['unit_price'] < 0 or item['units'] < 0:
                raise ValueError('Cost and consumption must be nonnegative')
            record.update(scenario=round(item['unit_price'] * item['units'], 2),
                          formula='units * unit_price', assumptions={key: item[key] for key in keys})
        output.append(record)
    return output
