// java-kind: library

package com.example;

public enum EnumEqualsOnly {
    FIRST;

    @Override
    public boolean equals(Object other) {
        return other != null;
    }
}
