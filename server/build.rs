// Ghi phiên bản (commit git ngắn + giờ build) vào TAMQUOC_VERSION để hiện ở log và gửi trong `welcome.ver`.
use std::process::Command;

fn git(args: &[&str]) -> Option<String> {
    let o = Command::new("git").args(args).output().ok()?;
    o.status.success().then(|| String::from_utf8_lossy(&o.stdout).trim().to_string()).filter(|s| !s.is_empty())
}

fn main() {
    println!("cargo:rerun-if-env-changed=GIT_REV");
    let rev = git(&["rev-parse", "--short", "HEAD"])
        .or_else(|| std::env::var("GIT_REV").ok().filter(|s| !s.is_empty()))
        .unwrap_or_else(|| "dev".into());
    let date = Command::new("date").env("TZ", "Asia/Ho_Chi_Minh").arg("+%d/%m %H:%M").output().ok()
        .map(|o| String::from_utf8_lossy(&o.stdout).trim().to_string()).unwrap_or_default();
    println!("cargo:rustc-env=TAMQUOC_VERSION={rev} ({date})");
    // build lại khi đổi commit (git pull) dù mã server không đổi
    if let Some(dir) = git(&["rev-parse", "--git-dir"]) {
        println!("cargo:rerun-if-changed={dir}/HEAD");
        if let Some(r) = git(&["symbolic-ref", "-q", "HEAD"]) {
            println!("cargo:rerun-if-changed={dir}/{r}");
        }
    }
    println!("cargo:rerun-if-changed=src");
}
