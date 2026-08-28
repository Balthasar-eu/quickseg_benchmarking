#!/usr/bin/Rscript
library('DNAcopy')
sink("/dev/null")
args = commandArgs(trailingOnly = TRUE)
inputfile <- args[1]

alpha = 0.001
if (length(args) > 1) {
    alpha = as.numeric(args[2])
}

table = read.delim(inputfile)
table$chrom = "chr1"
cnarr = CNA(log2(table$value),table$chrom,table$pos,data.type="logratio", presorted=T)

start = Sys.time()

segout = segment(cnarr, alpha=alpha)

end = Sys.time() - start

sink()
cat(as.numeric(end) * 1000)

colnames(segout$output) <- c("ID", "chrom","start","end","idx","x")
segout$output$x <- 2**segout$output$x
write.table(segout$output, file='out/cbs.tsv', quote=FALSE, sep='\t', row.names=F)
