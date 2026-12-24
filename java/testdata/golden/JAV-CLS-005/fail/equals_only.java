// java-kind: library

package com.example;

public class EqualsOnly {
    @Override
    public boolean equals(Object other) {
        return other != null;
    }
}
