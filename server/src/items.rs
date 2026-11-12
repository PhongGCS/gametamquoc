//! Inventory helpers: stacking add/remove/count over a slot vector.

use crate::data::Data;
use crate::player::Stack;

pub type Slots = Vec<Option<Stack>>;

fn stack_max(data: &Data, item: &str) -> u32 {
    data.items.get(item).map(|d| d.stack.max(1)).unwrap_or(1)
}

/// Add an item; returns the quantity that did NOT fit (0 = all added).
pub fn add(slots: &mut Slots, data: &Data, item: &str, mut qty: u32, plus: u32) -> u32 {
    let max = stack_max(data, item);
    if max > 1 {
        for s in slots.iter_mut().flatten() {
            if qty == 0 {
                break;
            }
            if s.item == item && s.plus == plus && !s.has_ext() && s.qty < max {
                let n = (max - s.qty).min(qty);
                s.qty += n;
                qty -= n;
            }
        }
    }
    for s in slots.iter_mut() {
        if qty == 0 {
            break;
        }
        if s.is_none() {
            let n = max.min(qty);
            *s = Some(Stack { plus, ..Stack::new(item, n) });
            qty -= n;
        }
    }
    qty
}

/// Check whether every (item, qty) fits, without modifying.
pub fn can_add(slots: &Slots, data: &Data, items: &[(String, u32, u32)]) -> bool {
    let mut c = slots.clone();
    items.iter().all(|(i, q, p)| add(&mut c, data, i, *q, *p) == 0)
}

/// Add all or nothing.
pub fn add_all(slots: &mut Slots, data: &Data, items: &[(String, u32, u32)]) -> bool {
    if !can_add(slots, data, items) {
        return false;
    }
    for (i, q, p) in items {
        add(slots, data, i, *q, *p);
    }
    true
}

pub fn count(slots: &Slots, item: &str) -> u32 {
    slots.iter().flatten().filter(|s| s.item == item).map(|s| s.qty).sum()
}

/// Remove qty of an item (any plus level, plus-0 first). Returns false (and changes nothing) if not enough.
pub fn remove(slots: &mut Slots, item: &str, mut qty: u32) -> bool {
    if count(slots, item) < qty {
        return false;
    }
    for s in slots.iter_mut() {
        if qty == 0 {
            break;
        }
        if let Some(st) = s {
            if st.item == item {
                let n = st.qty.min(qty);
                st.qty -= n;
                qty -= n;
                if st.qty == 0 {
                    *s = None;
                }
            }
        }
    }
    true
}

/// Take `qty` from a specific slot. Returns the taken stack.
pub fn take_slot(slots: &mut Slots, slot: usize, qty: u32) -> Option<Stack> {
    let s = slots.get_mut(slot)?;
    let st = s.as_mut()?;
    let qty = if qty == 0 { st.qty } else { qty.min(st.qty) };
    let mut out = st.clone();
    out.qty = qty;
    st.qty -= qty;
    if st.qty == 0 {
        *s = None;
    }
    Some(out)
}

/// Thêm nguyên một chồng (giữ phẩm chất / dòng phụ). Trả số lượng KHÔNG vừa túi.
pub fn add_stack(slots: &mut Slots, data: &Data, st: &Stack) -> u32 {
    if !st.has_ext() {
        return add(slots, data, &st.item, st.qty, st.plus);
    }
    match slots.iter_mut().find(|s| s.is_none()) {
        Some(s) => {
            *s = Some(st.clone());
            0
        }
        None => st.qty,
    }
}
