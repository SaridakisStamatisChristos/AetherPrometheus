//! Evaluate a frozen portable dictionary. Only the sensor callback sees a target.
use std::collections::BTreeSet;
use std::io::{self, Read};

fn identify(pool: &BTreeSet<Vec<usize>>, n: usize, mut sensor: impl FnMut(usize) -> usize)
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

fn main() {
    let mut raw = String::new();
    io::stdin().read_to_string(&mut raw).unwrap();
    let mut lines = raw.lines();
    while let Some(header) = lines.next() {
        let numbers = |s: &str| s.split_whitespace().map(|x| x.parse::<usize>().unwrap()).collect::<Vec<_>>();
        let [n, size, cases] = numbers(header)[..] else { panic!("bad header") };
        let mut next = || {
            let v = numbers(lines.next().unwrap());
            assert!(v.len()==n && v.iter().all(|&x| x<n));
            v
        };
        let dict: Vec<_> = (0..size).map(|_| next()).collect();
        let mut pool = BTreeSet::new();
        for a in &dict {
            pool.insert(a.clone());
            for b in &dict { pool.insert(a.iter().map(|&x| b[x]).collect()); }
        }
        for _ in 0..cases {
            let target = next();
            let prediction = identify(&pool,n,|i| target[i]);
            println!("{}",prediction.map(|v| v.iter().map(usize::to_string).collect::<Vec<_>>().join(" ")).unwrap_or_else(|| "?".into()));
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn distinct_probes_and_abstention() {
        let pool = BTreeSet::from([vec![0;13],vec![1;13]]);
        let mut inputs = BTreeSet::new();
        assert_eq!(identify(&pool,13,|i| {assert!(inputs.insert(i)); 1}),Some(vec![1;13]));
        assert_eq!(inputs.len(),5);
        assert!(identify(&pool,13,|_| 3).is_none());
    }
}
