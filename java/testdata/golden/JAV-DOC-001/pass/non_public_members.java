// java-kind: library

package com.example;

/** Holder. */
public class NonPublicMembers {
    private int hidden;
    int shared;

    NonPublicMembers() {
    }

    private void secret() {
    }

    void helper() {
    }
}
