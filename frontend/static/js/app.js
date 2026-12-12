// JavaScript di sini hanya untuk kenyamanan tampilan. Semua logika keuangan ada di backend (Python).

// 1) Format nominal Rupiah saat mengetik: 1500000 -> Rp 1.500.000
document.querySelectorAll("input[data-rupiah]").forEach(function (input) {
  function format() {
    const digits = input.value.replace(/\D/g, "");
    input.value = digits ? "Rp " + Number(digits).toLocaleString("id-ID") : "";
  }
  input.addEventListener("input", format);
  if (input.value) format();
});

// 2) Dialog konfirmasi untuk form berisi atribut data-confirm="pesan"
document.querySelectorAll("form[data-confirm]").forEach(function (form) {
  form.addEventListener("submit", function (e) {
    if (!confirm(form.dataset.confirm)) e.preventDefault();
  });
});

// 3) Pilih warna dari swatch pada halaman Anggaran
document.querySelectorAll(".swatch").forEach(function (btn) {
  btn.addEventListener("click", function () {
    document.getElementById("color").value = btn.dataset.color;
  });
});
