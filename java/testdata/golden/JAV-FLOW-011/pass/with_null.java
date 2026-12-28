// java-kind: library

package com.example;

public class WithNull {
    boolean isNull(Integer a) {
        return a == null;
    }

    boolean notNull(Integer a) {
        return null != a;
    }
}
