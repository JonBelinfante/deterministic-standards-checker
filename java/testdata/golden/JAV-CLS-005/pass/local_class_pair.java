// java-kind: library

package com.example;

public class LocalClassPair {
    Object make() {
        class Key {
            @Override
            public boolean equals(Object other) {
                return other != null;
            }

            @Override
            public int hashCode() {
                return 1;
            }
        }
        return new Key();
    }
}
