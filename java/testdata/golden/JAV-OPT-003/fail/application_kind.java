// java-kind: application

package com.example;

public class ApplicationKind {
    public String pick(String name, String fallback) {
        return name != null ? name : fallback;
    }
}
