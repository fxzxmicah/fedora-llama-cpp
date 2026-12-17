#include <cuda.h>
#include <cuda_runtime.h>
#include <cublas_v2.h>
#include <cublasLt.h>
#include <cub/cub.cuh>

__global__ void initialize(float *value) {
    *value = 1.0f;
}

int main() {
    if (cuInit(0) != CUDA_SUCCESS) {
        return 1;
    }
    float *value = nullptr;
    if (cudaMalloc(&value, sizeof(*value)) != cudaSuccess) {
        return 1;
    }
    initialize<<<1, 1>>>(value);
    cublasHandle_t handle;
    const auto status = cublasCreate(&handle);
    if (status == CUBLAS_STATUS_SUCCESS) {
        cublasDestroy(handle);
    }
    cublasLtHandle_t lt_handle;
    const auto lt_status = cublasLtCreate(&lt_handle);
    if (lt_status == CUBLAS_STATUS_SUCCESS) {
        cublasLtDestroy(lt_handle);
    }
    cudaFree(value);
    return status == CUBLAS_STATUS_SUCCESS && lt_status == CUBLAS_STATUS_SUCCESS ? 0 : 1;
}
