# C99 + standard library only. No network, no keys, no third-party packages.
CC ?= cc
CFLAGS ?= -std=c99 -O2 -Wall -Wextra -pedantic
OUT ?= .
all: $(OUT)/analyse $(OUT)/selfrec
$(OUT)/analyse: analyse.c backtest.c foresight.c backtest.h foresight.h
	$(CC) $(CFLAGS) -o $@ analyse.c backtest.c foresight.c -lm
$(OUT)/test_foresight: test_foresight.c foresight.c foresight.h
	$(CC) $(CFLAGS) -o $@ test_foresight.c foresight.c -lm
$(OUT)/test_backtest: test_backtest.c backtest.c foresight.c backtest.h foresight.h
	$(CC) $(CFLAGS) -o $@ test_backtest.c backtest.c foresight.c -lm
$(OUT)/selfrec: selfrec_cli.c selfrec.c foresight.c selfrec.h foresight.h
	$(CC) $(CFLAGS) -o $@ selfrec_cli.c selfrec.c foresight.c -lm
$(OUT)/test_selfrec: test_selfrec.c selfrec.c foresight.c selfrec.h foresight.h
	$(CC) $(CFLAGS) -o $@ test_selfrec.c selfrec.c foresight.c -lm
# If this folder cannot run programs, use: make test OUT=/tmp
test: $(OUT)/test_foresight $(OUT)/test_backtest $(OUT)/test_selfrec $(OUT)/analyse
	$(OUT)/test_foresight
	$(OUT)/test_backtest
	$(OUT)/test_selfrec $(OUT)/selfrec_test_SELF.md
	@$(OUT)/analyse missing-file-that-does-not-exist.csv >/dev/null 2>&1; \
	 if [ $$? -eq 3 ]; then echo "PASS missing data file fails safely with a message"; \
	 else echo "FAIL missing data file"; exit 1; fi
clean:
	rm -f analyse selfrec test_foresight test_backtest test_selfrec
.PHONY: all test clean
