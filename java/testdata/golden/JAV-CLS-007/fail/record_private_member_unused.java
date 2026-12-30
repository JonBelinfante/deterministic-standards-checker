// java-kind: library

package com.example;

public record RecordPrivateMemberUnused(int unused) {
    private static int hidden;
}
