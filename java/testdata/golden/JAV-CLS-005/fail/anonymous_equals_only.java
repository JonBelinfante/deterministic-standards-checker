// java-kind: library

package com.example;

public class AnonymousEqualsOnly {
    Object make() {
        return new Object() {
            @Override
            public boolean equals(Object x) {
                return true;
            }
        };
    }
}
