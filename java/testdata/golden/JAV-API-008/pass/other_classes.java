// java-kind: library

package com.example;

import java.math.BigDecimal;
import java.math.BigInteger;
import java.util.concurrent.atomic.AtomicInteger;

public class OtherClasses {
    public Object[] run() {
        return new Object[] {
            new BigInteger("1"),
            new BigDecimal("1.5"),
            new AtomicInteger(1),
            new Object(),
            new StringBuilder("a"),
            new IntegerHolder(1),
            new Integers(),
        };
    }

    private static final class IntegerHolder {
        IntegerHolder(int value) {
        }
    }

    private static final class Integers {
    }
}
