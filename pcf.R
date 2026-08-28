#!/usr/bin/Rscript
sink("/dev/null")
suppressPackageStartupMessages(library('copynumber', warn.conflicts=FALSE, quietly=TRUE))

args = commandArgs(trailingOnly = TRUE)
inputfile <- args[1]

gamma = 40
if (length(args) > 1) {
    gamma = as.numeric(args[2])
}

table = read.delim(inputfile)

start = Sys.time()

segout = pcfPlain(table,gamma=gamma)

end = Sys.time() - start

sink()
cat(as.numeric(end) * 1000)
colnames(segout) <- c("ID","start","end","nprobes","x")
write.table(segout, file='out/pcf.tsv', quote=FALSE, sep='\t', row.names=F)
