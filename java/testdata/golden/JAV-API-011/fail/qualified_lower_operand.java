// java-kind: library

package com.example;

public class QualifiedLowerOperand {
    public String run(User user, int count) {
        return String.format("user " + user.name, count);
    }

    private static final class User {
        private String name;
    }
}
