// java-kind: library

package com.example;

public class LocalClassHashCodeOnly {
    Object make() {
        class Key {
            @Override
            public int hashCode() {
                return 1;
            }
        }
        return new Key();
    }
}
