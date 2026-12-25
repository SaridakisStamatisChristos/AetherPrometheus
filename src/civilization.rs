use std::collections::BTreeSet;

pub fn identify(pool: &BTreeSet<Vec<usize>>, n: usize, mut sensor: impl FnMut(usize) -> usize)
    -> Option<Vec<usize>> {
    let mut live: Vec<_> = pool.iter().collect();
    let mut used = Vec::new();
    for _ in 0..5 {
        if live.is_empty() { return None; }
        let x = (0..n).filter(|i| !used.contains(i)).min_by_key(|&i| {
            let mut bins = vec![0; n];
            for v in &live { bins[v[i]] += 1; }
            let gap = used.iter().map(|&j| i.abs_diff(j)).min().unwrap_or(n);
            (bins.into_iter().max().unwrap(), n-gap)
        })?;
        used.push(x);
        let y = sensor(x);
        live.retain(|v| v[x]==y);
    }
    if live.len()==1 { Some(live[0].clone()) } else { None }
}

