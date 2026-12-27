/* A benign symbol target. No kernel access or crash required. */
static unsigned int apply_mode(unsigned int width)
{
    return width ? 1 : 0;
}

int main(void)
{
    return apply_mode(0);
}
