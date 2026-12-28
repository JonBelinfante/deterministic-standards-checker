// java-kind: library

package com.example;

public class DeclaredInFile {
    public Object digest() {
        return MessageDigest.getInstance("MD5");
    }

    private static final class MessageDigest {
        static Object getInstance(String name) {
            return name;
        }
    }
}
