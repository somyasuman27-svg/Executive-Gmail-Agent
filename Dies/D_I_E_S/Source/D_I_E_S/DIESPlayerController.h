// Copyright (c) 2026 DIES Project. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "DIESPlayerController.generated.h"

class UInputMappingContext;

UCLASS()
class D_I_E_S_API ADIESPlayerController : public APlayerController
{
	GENERATED_BODY()

public:
	ADIESPlayerController();

	UFUNCTION(BlueprintCallable, Category = "Camera")
	void RequestCameraSwitch();

protected:
	virtual void BeginPlay() override;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputMappingContext> DefaultMappingContext;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera")
	bool bIsFirstPerson;
};
