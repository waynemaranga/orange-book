# TODO
- [ ] consider changing `i_yy` to `i_y` for radius of gyration to keep database columns consistent between json and sql so `I_yy` stays `I_yy` and `i_yy` becomes `i_y`.
- [ ] do an attibute check on the json data e.g `N` and `n` can be renamed, `A` can be `Area` so that other `a` can stay `a`.
- [ ] Because of this, let sqlite be generated from the json data so that it is consistent with updates; don't ship a pre-made sqlite database.