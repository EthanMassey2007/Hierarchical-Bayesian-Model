library(data.table)
# Load just the index constructors, without starting model fits.
for (n in c(10,11)) {
  file <- list.files("models/r_inla/spatial", pattern=paste0("^spatial_inla_model_s",n,"_.*[.]R$"), full.names=TRUE)
  expressions <- parse(file)
  name <- if (n==10) "add_time_slope_index" else "add_spacetime_slope_indices"
  # S10's helper name is detected from its existing declaration.
  found <- Filter(function(x) is.call(x) && identical(x[[1]], as.name("<-")) &&
                   grepl("^add_.*(index|indices)$", as.character(x[[2]])[1]), as.list(expressions))
  stopifnot(length(found)==1L)
  eval(found[[1]])
  fn <- get(as.character(found[[1]][[2]]))
  dt <- data.table(municipio="a", ibge_code=1L, year=2020L, week=c(1L,2L,5L),
                   date=as.Date("2020-01-06")+c(0,7,28))
  value <- fn(dt)
  lookup <- if (n==10) value$slope_lookup else value$time_lookup
  stopifnot(identical(lookup$rainfall_time_idx, c(1L,2L,5L)))
}
source("scripts/analysis/reuse_evaluation.R")
registry <- data.table(model=c("S2","S6","S10","S11"), script_path=paste0("/repo/",c("S2","S6","S10","S11"),".R"))
old <- data.table(path=c(registry$script_path,"/repo/config.csv"), md5="old")
now <- copy(old); now[path=="/repo/S10.R",md5:="new"]
stopifnot(identical(required_refits(old,now,registry,"/repo"),"S10"))
now <- copy(old); now[path=="/repo/config.csv",md5:="new"]
stopifnot(setequal(required_refits(old,now,registry,"/repo"),registry$model))
now <- copy(old); now[path=="/repo/S2.R",md5:="new"]
stopifnot(setequal(required_refits(old,now,registry,"/repo"),c("S2","S10","S11")))
cat("Calendar gaps and safe partial-refit dependency checks passed.\n")
