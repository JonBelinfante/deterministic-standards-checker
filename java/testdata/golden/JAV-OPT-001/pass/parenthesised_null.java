// java-kind: library

package com.example;

import java.util.List;

public class ParenthesisedNull {
    public List<String> wrapped() {
        return (null);
    }

    public List<String> cast() {
        return (List<String>) null;
    }
}
