// java-kind: library

package com.example;

public class NonPrivateNotJudged {
    int packageField;
    protected int protectedField;
    public int publicField;

    void packageMethod() {}

    protected void protectedMethod() {}

    public void publicMethod() {}
}
