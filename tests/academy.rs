use aether_prometheus::academy::Academy;
use aether_prometheus::{point, SIZE};

#[test]
fn distinct_levels_and_disagreement_witnesses() {
    let a = Academy::primitive();
    let id = a.concepts.iter().position(|c| {
        (0..SIZE).all(|i| (0..SIZE).all(|j| {
            let norm = |k| { let (x,y) = point(k); x.abs().max(y.abs()) };
            (norm(i)==norm(j)) == (c.levels[i]==c.levels[j])
        }))
    }).unwrap();
    let mut w = std::array::from_fn(|i| SIZE-1-i);
    assert_eq!(a.audit(id,&w), Ok(()));
    w[0] = 24;
    assert_eq!(a.audit(id,&w), Err(0));
}

#[test]
fn questions_are_unique_and_charged() {
    let a = Academy::primitive();
    let mut paid = Vec::new();
    let f = a.inquire([1,0,1,1],7,|i| {
        assert!(!paid.contains(&i));
        paid.push(i);
        SIZE-1-i
    });
    assert_eq!(paid,f.questions);
    assert_eq!(paid.len(),7);
    assert!(f.survivors>0);
}

#[test]
fn derivations_are_deduplicated() {
    let mut a = Academy::primitive();
    let old = a.concepts.len();
    a.promote(0);
    let new = a.concepts.len();
    assert!(new>old);
    a.promote(0);
    assert_eq!(a.concepts.len(),new);
    assert!(a.concepts[old..].iter().all(|c| c.parent==Some(0)));
}

#[test]
fn research_target_separates_competing_claims() {
    let a = Academy::primitive();
    let (i,j) = a.objective(&[0,1].into()).unwrap();
    let equivalent = |id: usize| a.concepts[id].levels[i] == a.concepts[id].levels[j];
    assert_ne!(equivalent(0),equivalent(1));
    assert!(a.objective(&[0].into()).is_none());
}
