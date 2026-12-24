// java-kind: library

package com.example;

public class NamePrefix {
    public boolean ready(User user, User userName) {
        return user != null && userName.trim() != null;
    }
}
