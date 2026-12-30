// java-kind: library

package com.example;

public record RecordEqualsOnly(int id) {
    @Override
    public boolean equals(Object other) {
        return other != null;
    }
}
