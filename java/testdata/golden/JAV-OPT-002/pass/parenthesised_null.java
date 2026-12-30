// java-kind: library

package com.example;

public class ParenthesisedNull {
    public String wrapped() {
        return (null);
    }

    public String cast() {
        return (String) null;
    }
}
