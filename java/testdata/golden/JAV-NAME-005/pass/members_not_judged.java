// java-kind: library

package com.example;

public enum MembersNotJudged {
    LOW(1);

    private final int rank;

    MembersNotJudged(int rank) {
        this.rank = rank;
    }
}
