CC ?= cc
CFLAGS ?= -std=c99 -O2 -Wall -Wextra -pedantic
test: test_foresight
	./test_foresight
test_foresight: test_foresight.c foresight.c foresight.h
	$(CC) $(CFLAGS) -o $@ test_foresight.c foresight.c -lm
clean:
	rm -f test_foresight
.PHONY: test clean
