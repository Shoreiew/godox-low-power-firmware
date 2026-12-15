ENTRY(manual_read)
SECTIONS {
  .hook  0x0800A2A6 : { KEEP(*(.text.hook)) }
  .clamp 0x0800BE40 : { KEEP(*(.text.clamp)) }
  ASSERT(SIZEOF(.hook) == 4, "M read must replace only two halfwords")
  ASSERT(SIZEOF(.clamp) == 12, "unexpected M guard length")
  ASSERT(ADDR(.clamp) + SIZEOF(.clamp) <= 0x0800C000, "outside X5 S")
}
