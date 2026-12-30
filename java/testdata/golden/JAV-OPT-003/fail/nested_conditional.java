// java-kind: library

package com.example;

public class NestedConditional {
    public String pick(String first, String second, String third) {
        return first != null ? first : second != null ? second : third;
    }
}
