use aether_prometheus::genesis::*;

#[test]
fn rejects_broken_order() {
    let edges: Vec<_> = (1..N).map(|i|(i,i-1)).collect();
    assert_eq!(coordinates(&edges).unwrap()[0],N-1);
    assert!(coordinates(&edges[1..]).is_none());
    assert!(coordinates(&[(1,2),(2,1)]).is_none());
}

#[test]
fn translation_and_nontrivial_witnesses() {
    let up = std::array::from_fn(|i| (i+1).min(N-1));
    let down = std::array::from_fn(|i| i.saturating_sub(1));
    let flip = std::array::from_fn(|i| N-1-i);
    let mut a = Culture::new("x",&[up,down,flip]);
    let b = Culture::new("y",&[flip,up]);
    assert_eq!(b.translate(up),Some("y1"));
    assert_eq!(b.translate(down),None);
    let mut seed = 12;
    for _ in 0..5 { a.evolve(&mut seed,true); }
    let claims = a.conjectures();
    assert!(claims.iter().any(|c| c.counterexample.is_some()));
    assert!(claims.iter().any(|c| c.counterexample.is_none()));
    let pool = a.hypotheses();
    assert!(identify(&pool,0,|_| unreachable!()).is_none());
    assert_eq!(identify(&pool,N,|i| up[i]),Some(up));
}
