# TODO
- [ ] consider changing `i_yy` to `i_y` for radius of gyration to keep database columns consistent between json and sql so `I_yy` stays `I_yy` and `i_yy` becomes `i_y`.
- [ ] do an attibute check on the json data e.g `N` and `n` can be renamed, `A` can be `Area` so that other `a` can stay `a`.
- [ ] Because of this, let sqlite be generated from the json data so that it is consistent with updates; don't ship a pre-made sqlite database.
- [ ] Resolve HE, HEB, HEM, HEA: <https://eurocodeapplied.com/design/en1993/ipe-hea-heb-hem-design-properties>
  - Keep serial sizes, many sources have markers as they are in current database
  - Make a smaller parser that can do HEA, HEAA, all the AA or all the B's and M's and whatever
- [ ] You can make variants in the classes, e.g. IPE, HEA, HEAA, HEB, HEM, etc. can be variants of a base class `ISection` or `HSection`.
- [ ] Make sure to handle where designation and serial size are the same especially in IPE
- [ ] Make sure for unequal angles `i_zz` is actually `i_zz` for specific `s` values